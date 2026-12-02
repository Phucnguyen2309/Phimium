package com.be;

import com.be.dto.request.LoginRequest;
import com.be.dto.request.RegisterRequest;
import com.be.dto.request.UpgradeBuddyRequest;
import com.be.entity.EmailOtp;
import com.be.entity.PendingRegistration;
import com.be.entity.User;
import com.be.enums.UserRole;
import com.be.enums.UserStatus;
import com.be.exception.AppException;
import com.be.exception.ErrorCode;
import com.be.mapper.BuddyMapper;
import com.be.mapper.UserMapper;
import com.be.repository.EmailOtpRepository;
import com.be.repository.PendingRegistrationRepository;
import com.be.repository.UserRepository;
import com.be.service.*;
import com.be.service.impl.*;
import com.be.util.DateTimeUtils;
import jakarta.persistence.EntityManagerFactory;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Import;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;
import org.springframework.jdbc.datasource.embedded.EmbeddedDatabaseBuilder;
import org.springframework.jdbc.datasource.embedded.EmbeddedDatabaseType;
import org.springframework.mail.MailSendException;
import org.springframework.orm.jpa.JpaTransactionManager;
import org.springframework.orm.jpa.LocalContainerEntityManagerFactoryBean;
import org.springframework.orm.jpa.vendor.HibernateJpaVendorAdapter;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.annotation.EnableTransactionManagement;
import org.springframework.transaction.support.TransactionTemplate;

import javax.sql.DataSource;
import java.time.LocalDate;
import java.util.Map;
import java.util.function.Consumer;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;

@SpringJUnitConfig(RegistrationOtpTests.Config.class)
class RegistrationOtpTests {
    private static final String EMAIL = "new@example.com";
    private static final String PHONE = "0912345678";

    @Autowired private AuthService authService;
    @Autowired private EmailOtpService otpService;
    @Autowired private UserService userService;
    @Autowired private BuddyService buddyService;
    @Autowired private UserRepository users;
    @Autowired private PendingRegistrationRepository pendingRegistrations;
    @Autowired private EmailOtpRepository legacyOtps;
    @Autowired private PasswordEncoder encoder;
    @Autowired private EmailService emailService;
    @Autowired private JwtService jwtService;
    @Autowired private PlatformTransactionManager transactionManager;

    @BeforeEach
    void resetExternalServices() {
        reset(emailService, jwtService);
        when(jwtService.generateAccessToken(any(User.class))).thenReturn("access-token");
        when(jwtService.generateRefreshToken(any(User.class))).thenReturn("refresh-token");
    }

    @AfterEach
    void cleanDatabase() {
        legacyOtps.deleteAll();
        pendingRegistrations.deleteAll();
        users.deleteAll();
    }

    @Test
    void registrationOnlyStoresPendingDetailsAndSendsOtp() {
        RegisterRequest request = request(" NEW@Example.com ", PHONE);

        var response = authService.register(request);

        assertThat(response.getUsername()).isEqualTo(EMAIL);
        assertThat(users.count()).isZero();
        PendingRegistration pending = onlyPending();
        assertThat(pending.getEmail()).isEqualTo(EMAIL);
        assertThat(encoder.matches(request.getPassword(), pending.getPasswordHash())).isTrue();
        assertThat(encoder.matches(sentOtp(EMAIL, 1), pending.getOtpHash())).isTrue();
        assertThat(pending.getExpireAt()).isEqualTo(pending.getLastSentAt().plusMinutes(5));
        assertThat(pending.getAttempts()).isZero();
        verifyNoInteractions(jwtService);
    }

    @Test
    void validOtpCreatesVerifiedAccountAndAllowsLogin() {
        RegisterRequest request = request(EMAIL, PHONE);
        authService.register(request);

        otpService.verifyOtp(" NEW@Example.com ", sentOtp(EMAIL, 1));

        User user = users.findByEmail(EMAIL).orElseThrow();
        assertThat(user.isEmailVerified()).isTrue();
        assertThat(user.isProfileCompleted()).isTrue();
        assertThat(user.getStatus()).isEqualTo(UserStatus.ACTIVE);
        assertThat(user.getRole()).isEqualTo(UserRole.USER);
        assertThat(user.getFullName()).isEqualTo(request.getFullName());
        assertThat(user.getPhone()).isEqualTo(PHONE);
        assertThat(user.getBirthday()).isEqualTo(request.getBirthday());
        assertThat(encoder.matches(request.getPassword(), user.getPassword())).isTrue();
        assertThat(pendingRegistrations.count()).isZero();
        LoginRequest login = new LoginRequest();
        login.setEmail(EMAIL);
        login.setPassword(request.getPassword());
        assertThat(authService.login(login).getAccessToken()).isEqualTo("access-token");
        otpService.verifyOtp(EMAIL, sentOtp(EMAIL, 1));
        assertThat(users.count()).isEqualTo(1);
    }

    @Test
    void pendingRegistrationCannotLoginOrAppearInAdminList() {
        RegisterRequest request = request(EMAIL, PHONE);
        authService.register(request);
        LoginRequest login = new LoginRequest();
        login.setEmail(EMAIL);
        login.setPassword(request.getPassword());

        expectError(ErrorCode.INVALID_CREDENTIALS, () -> authService.login(login));

        assertThat(userService.getAdminUsers(null, null, null, PageRequest.of(0, 20))).isEmpty();
        assertThat(users.countByRoleAndEmailVerifiedTrue(UserRole.USER)).isZero();
        verifyNoInteractions(jwtService);
    }

    @Test
    void invalidAttemptsCommitAndLockOtpAfterFiveFailures() {
        authService.register(request(EMAIL, PHONE));
        String correctOtp = sentOtp(EMAIL, 1);
        String incorrectOtp = correctOtp.equals("000000") ? "111111" : "000000";

        for (int attempt = 1; attempt <= 5; attempt++) {
            expectError(ErrorCode.OTP_INVALID, () -> otpService.verifyOtp(EMAIL, incorrectOtp));
            assertThat(onlyPending().getAttempts()).isEqualTo(attempt);
        }

        expectError(ErrorCode.OTP_MANY_ATTEMPTS, () -> otpService.verifyOtp(EMAIL, correctOtp));
        assertThat(users.count()).isZero();
    }

    @Test
    void expiredOtpCannotCreateAccountAndCanBeResent() {
        authService.register(request(EMAIL, PHONE));
        String expiredOtp = sentOtp(EMAIL, 1);
        updatePending(pending -> {
            pending.setExpireAt(DateTimeUtils.nowVietnam().minusMinutes(1));
            pending.setLastSentAt(DateTimeUtils.nowVietnam().minusMinutes(6));
        });

        expectError(ErrorCode.OTP_EXPIRE, () -> otpService.verifyOtp(EMAIL, expiredOtp));
        assertThat(users.count()).isZero();
        assertThat(pendingRegistrations.count()).isEqualTo(1);

        otpService.resendOtp(EMAIL);
        otpService.verifyOtp(EMAIL, sentOtp(EMAIL, 2));
        assertThat(users.findByEmail(EMAIL)).isPresent();
    }

    @Test
    void resendEnforcesCooldownAndPreservesRegistrationDetails() {
        authService.register(request(EMAIL, PHONE));
        PendingRegistration original = onlyPending();
        expectError(ErrorCode.OTP_RESEND, () -> otpService.resendOtp(EMAIL));
        updatePending(pending -> {
            pending.setLastSentAt(DateTimeUtils.nowVietnam().minusMinutes(2));
            pending.setAttempts(5);
        });

        otpService.resendOtp(" NEW@EXAMPLE.COM ");

        PendingRegistration refreshed = onlyPending();
        assertThat(refreshed.getPasswordHash()).isEqualTo(original.getPasswordHash());
        assertThat(refreshed.getFullName()).isEqualTo(original.getFullName());
        assertThat(refreshed.getPhone()).isEqualTo(original.getPhone());
        assertThat(refreshed.getOtpHash()).isNotEqualTo(original.getOtpHash());
        assertThat(refreshed.getAttempts()).isZero();
        assertThat(encoder.matches(sentOtp(EMAIL, 2), refreshed.getOtpHash())).isTrue();
        assertThat(users.count()).isZero();
    }

    @Test
    void registeringAgainDuringCooldownDoesNotOverwritePendingDetails() {
        authService.register(request(EMAIL, PHONE));
        PendingRegistration original = onlyPending();
        RegisterRequest retry = request(EMAIL, "0987654321");
        retry.setPassword("Changed123!");

        expectError(ErrorCode.OTP_RESEND, () -> authService.register(retry));

        PendingRegistration unchanged = onlyPending();
        assertThat(unchanged.getPasswordHash()).isEqualTo(original.getPasswordHash());
        assertThat(unchanged.getPhone()).isEqualTo(PHONE);
        assertThat(unchanged.getOtpHash()).isEqualTo(original.getOtpHash());
        assertThat(users.count()).isZero();
    }

    @Test
    void registeringAgainAfterCooldownReplacesPendingDetailsWithoutCreatingAccount() {
        authService.register(request(EMAIL, PHONE));
        var pendingId = onlyPending().getId();
        updatePending(pending -> pending.setLastSentAt(DateTimeUtils.nowVietnam().minusMinutes(2)));
        RegisterRequest retry = request(EMAIL, "0987654321");
        retry.setPassword("Changed123!");
        retry.setFullName("Updated Name");

        authService.register(retry);

        assertThat(users.count()).isZero();
        assertThat(pendingRegistrations.count()).isEqualTo(1);
        assertThat(onlyPending().getId()).isEqualTo(pendingId);
        otpService.verifyOtp(EMAIL, sentOtp(EMAIL, 2));
        User user = users.findByEmail(EMAIL).orElseThrow();
        assertThat(user.getPhone()).isEqualTo(retry.getPhone());
        assertThat(user.getFullName()).isEqualTo(retry.getFullName());
        assertThat(encoder.matches(retry.getPassword(), user.getPassword())).isTrue();
    }

    @Test
    void phoneIsOnlyClaimedWhenOtpIsVerified() {
        authService.register(request(EMAIL, PHONE));
        authService.register(request("other@example.com", PHONE));
        assertThat(users.count()).isZero();

        otpService.verifyOtp("other@example.com", sentOtp("other@example.com", 1));

        expectError(ErrorCode.PHONE_ALREADY_EXISTS, () -> otpService.verifyOtp(EMAIL, sentOtp(EMAIL, 1)));
        assertThat(users.count()).isEqualTo(1);
        assertThat(users.findByEmail(EMAIL)).isEmpty();
        assertThat(pendingRegistrations.count()).isEqualTo(1);
    }

    @Test
    void verifiedEmailAndPhoneCannotBeRegisteredAgain() {
        authService.register(request(EMAIL, PHONE));
        otpService.verifyOtp(EMAIL, sentOtp(EMAIL, 1));

        expectError(ErrorCode.EMAIL_ALREADY_EXISTS, () -> authService.register(request(EMAIL, "0987654321")));
        expectError(ErrorCode.PHONE_ALREADY_EXISTS, () -> authService.register(request("other@example.com", PHONE)));
        assertThat(pendingRegistrations.count()).isZero();
    }

    @Test
    void smtpFailureRollsBackPendingRegistration() {
        doThrow(new MailSendException("SMTP unavailable")).when(emailService).sendOtpEmail(anyString(), anyString());

        assertThatThrownBy(() -> authService.register(request(EMAIL, PHONE))).isInstanceOf(MailSendException.class);

        assertThat(users.count()).isZero();
        assertThat(pendingRegistrations.count()).isZero();
    }

    @Test
    void smtpFailureOnResendPreservesOriginalOtp() {
        authService.register(request(EMAIL, PHONE));
        String originalOtp = sentOtp(EMAIL, 1);
        updatePending(pending -> pending.setLastSentAt(DateTimeUtils.nowVietnam().minusMinutes(2)));
        PendingRegistration original = onlyPending();
        doThrow(new MailSendException("SMTP unavailable")).when(emailService).sendOtpEmail(anyString(), anyString());

        assertThatThrownBy(() -> otpService.resendOtp(EMAIL)).isInstanceOf(MailSendException.class);

        assertThat(onlyPending().getOtpHash()).isEqualTo(original.getOtpHash());
        assertThat(onlyPending().getLastSentAt()).isEqualTo(original.getLastSentAt());
        otpService.verifyOtp(EMAIL, originalOtp);
        assertThat(users.findByEmail(EMAIL)).isPresent();
    }

    @Test
    void legacyUnverifiedAccountIsHiddenUntilItsOtpIsVerified() {
        User legacy = legacyUser();
        legacyOtp(legacy);

        assertThat(userService.getAdminUsers(null, null, null, PageRequest.of(0, 20))).isEmpty();
        assertThat(users.countByRoleAndEmailVerifiedTrue(UserRole.USER)).isZero();

        otpService.verifyOtp(EMAIL, "123456");

        assertThat(users.count()).isEqualTo(1);
        assertThat(users.findByEmail(EMAIL).orElseThrow().isEmailVerified()).isTrue();
        assertThat(legacyOtps.count()).isZero();
        assertThat(userService.getAdminUsers("new@", UserRole.USER, UserStatus.ACTIVE, PageRequest.of(0, 20)))
                .extracting(response -> response.getEmail()).containsExactly(EMAIL);
        assertThat(users.countByRoleAndEmailVerifiedTrue(UserRole.USER)).isEqualTo(1);
    }

    @Test
    void legacyInvalidAttemptsPersistAndResendStillWorks() {
        User legacy = legacyUser();
        EmailOtp legacyOtp = legacyOtp(legacy);

        expectError(ErrorCode.OTP_INVALID, () -> otpService.verifyOtp(EMAIL, "000000"));
        assertThat(legacyOtps.findByUser(legacy).orElseThrow().getAttempts()).isEqualTo(1);
        otpService.resendOtp(EMAIL);
        assertThat(legacyOtps.findById(legacyOtp.getId()).orElseThrow().getAttempts()).isZero();
        otpService.verifyOtp(EMAIL, sentOtp(EMAIL, 1));
        assertThat(users.findByEmail(EMAIL).orElseThrow().isEmailVerified()).isTrue();
    }

    @Test
    void legacyUnverifiedAccountCannotBePromotedToBuddy() {
        User legacy = legacyUser();

        expectError(ErrorCode.EMAIL_NOT_VERIFIED,
                () -> buddyService.upgradeBuddy(legacy.getUserId(), new UpgradeBuddyRequest(), null));

        assertThat(users.findByEmail(EMAIL).orElseThrow().getRole()).isEqualTo(UserRole.USER);
    }

    @Test
    void unknownRegistrationCannotVerifyOrResend() {
        expectError(ErrorCode.USER_NOT_FOUND, () -> otpService.verifyOtp(EMAIL, "123456"));
        expectError(ErrorCode.USER_NOT_FOUND, () -> otpService.resendOtp(EMAIL));
        assertThat(users.count()).isZero();
        assertThat(pendingRegistrations.count()).isZero();
    }

    private RegisterRequest request(String email, String phone) {
        RegisterRequest request = new RegisterRequest();
        request.setEmail(email);
        request.setPassword("Password123!");
        request.setFullName(" Test User ");
        request.setBirthday(LocalDate.of(2000, 1, 1));
        request.setPhone(phone);
        return request;
    }

    private PendingRegistration onlyPending() {
        assertThat(pendingRegistrations.count()).isEqualTo(1);
        return pendingRegistrations.findAll().get(0);
    }

    private void updatePending(Consumer<PendingRegistration> update) {
        new TransactionTemplate(transactionManager).executeWithoutResult(status -> {
            PendingRegistration pending = pendingRegistrations.findLockedByEmail(EMAIL).orElseThrow();
            update.accept(pending);
        });
    }

    private String sentOtp(String email, int count) {
        ArgumentCaptor<String> otp = ArgumentCaptor.forClass(String.class);
        verify(emailService, times(count)).sendOtpEmail(eq(email), otp.capture());
        return otp.getValue();
    }

    private User legacyUser() {
        return users.saveAndFlush(User.builder().email(EMAIL).password(encoder.encode("Password123!"))
                .fullName("Legacy User").phone(PHONE).birthday(LocalDate.of(2000, 1, 1))
                .role(UserRole.USER).status(UserStatus.ACTIVE).emailVerified(false).profileCompleted(true).build());
    }

    private EmailOtp legacyOtp(User user) {
        return legacyOtps.saveAndFlush(EmailOtp.builder().user(user).otpHash(encoder.encode("123456"))
                .expireAt(DateTimeUtils.nowVietnam().plusMinutes(5)).attempts(0)
                .lastSentAt(DateTimeUtils.nowVietnam().minusMinutes(2)).build());
    }

    private void expectError(ErrorCode code, org.assertj.core.api.ThrowableAssert.ThrowingCallable action) {
        assertThatThrownBy(action).isInstanceOfSatisfying(AppException.class,
                exception -> assertThat(exception.getErrorCode()).isEqualTo(code));
    }

    @Configuration
    @EnableTransactionManagement
    @EnableJpaRepositories(basePackageClasses = UserRepository.class)
    @Import({AuthServiceImpl.class, EmailOtpServiceImpl.class, AuthTokenServiceImpl.class,
            UserServiceImpl.class, UserMapper.class, BuddyServiceImpl.class})
    static class Config {
        @Bean
        DataSource dataSource() {
            return new EmbeddedDatabaseBuilder().generateUniqueName(true).setType(EmbeddedDatabaseType.H2).build();
        }

        @Bean
        LocalContainerEntityManagerFactoryBean entityManagerFactory(DataSource dataSource) {
            var factory = new LocalContainerEntityManagerFactoryBean();
            factory.setDataSource(dataSource);
            factory.setPackagesToScan("com.be.entity");
            factory.setJpaVendorAdapter(new HibernateJpaVendorAdapter());
            factory.setJpaPropertyMap(Map.of("hibernate.hbm2ddl.auto", "create-drop"));
            return factory;
        }

        @Bean
        PlatformTransactionManager transactionManager(EntityManagerFactory factory) {
            return new JpaTransactionManager(factory);
        }

        @Bean PasswordEncoder passwordEncoder() { return new BCryptPasswordEncoder(4); }
        @Bean EmailService emailService() { return mock(EmailService.class); }
        @Bean JwtService jwtService() { return mock(JwtService.class); }
        @Bean BuddyMapper buddyMapper() { return new BuddyMapper(); }
        @Bean CloudinaryService cloudinaryService() { return mock(CloudinaryService.class); }
    }
}
