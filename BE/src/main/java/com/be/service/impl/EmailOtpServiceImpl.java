package com.be.service.impl;

import com.be.dto.request.RegisterRequest;
import com.be.entity.EmailOtp;
import com.be.entity.PendingRegistration;
import com.be.entity.User;
import com.be.enums.UserRole;
import com.be.enums.UserStatus;
import com.be.exception.AppException;
import com.be.exception.ErrorCode;
import com.be.repository.EmailOtpRepository;
import com.be.repository.PendingRegistrationRepository;
import com.be.repository.UserRepository;
import com.be.service.EmailOtpService;
import com.be.service.EmailService;
import com.be.util.DateTimeUtils;
import com.be.util.OtpUtils;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.Locale;

@Service
@RequiredArgsConstructor
public class EmailOtpServiceImpl implements EmailOtpService {
    private final EmailOtpRepository emailOtpRepository;
    private final PendingRegistrationRepository pendingRegistrationRepository;
    private final UserRepository userRepository;
    private final EmailService emailService;
    private final PasswordEncoder passwordEncoder;

    @Override
    @Transactional
    public void sendRegistrationOtp(RegisterRequest request) {
        String email = request.getEmail().trim().toLowerCase(Locale.ROOT);
        PendingRegistration pending = pendingRegistrationRepository.findLockedByEmail(email)
                .orElseGet(() -> PendingRegistration.builder().email(email).build());
        // Recheck after acquiring the pending lock: another request may just have verified it.
        if (userRepository.existsByEmail(email)) {
            throw new AppException(ErrorCode.EMAIL_ALREADY_EXISTS);
        }
        if (userRepository.existsByPhone(request.getPhone().trim())) {
            throw new AppException(ErrorCode.PHONE_ALREADY_EXISTS);
        }
        requireResendAllowed(pending.getLastSentAt());

        pending.setPasswordHash(passwordEncoder.encode(request.getPassword()));
        pending.setFullName(request.getFullName().trim());
        pending.setBirthday(request.getBirthday());
        pending.setPhone(request.getPhone().trim());
        sendPendingOtp(pending);
    }

    @Override
    @Transactional(noRollbackFor = AppException.class)
    public void verifyOtp(String email, String otp) {
        String normalizedEmail = email.trim().toLowerCase(Locale.ROOT);
        // Registrations created before this change still have users/email_otps records.
        User existingUser = userRepository.findLockedByEmail(normalizedEmail).orElse(null);
        if (existingUser != null) {
            verifyLegacyOtp(existingUser, otp);
            return;
        }

        PendingRegistration pending = pendingRegistrationRepository.findLockedByEmail(normalizedEmail)
                .orElseThrow(() -> new AppException(ErrorCode.USER_NOT_FOUND));
        requireValidOtpWindow(pending.getExpireAt(), pending.getAttempts());
        if (!passwordEncoder.matches(otp, pending.getOtpHash())) {
            pending.setAttempts(pending.getAttempts() + 1);
            pendingRegistrationRepository.save(pending);
            throw new AppException(ErrorCode.OTP_INVALID);
        }
        // A phone can be claimed by another verified account while this request is pending.
        if (userRepository.existsByPhone(pending.getPhone())) {
            throw new AppException(ErrorCode.PHONE_ALREADY_EXISTS);
        }

        User user = User.builder()
                .email(pending.getEmail()).password(pending.getPasswordHash())
                .fullName(pending.getFullName()).birthday(pending.getBirthday()).phone(pending.getPhone())
                .role(UserRole.USER).status(UserStatus.ACTIVE)
                .emailVerified(true).profileCompleted(true).build();
        userRepository.saveAndFlush(user);
        pendingRegistrationRepository.delete(pending);
    }

    @Override
    @Transactional
    public void resendOtp(String email) {
        String normalizedEmail = email.trim().toLowerCase(Locale.ROOT);
        User existingUser = userRepository.findLockedByEmail(normalizedEmail).orElse(null);
        if (existingUser != null) {
            if (existingUser.isEmailVerified()) {
                throw new AppException(ErrorCode.OTP_ALREADY_EXIST);
            }
            EmailOtp emailOtp = emailOtpRepository.findByUser(existingUser)
                    .orElseGet(() -> EmailOtp.builder().user(existingUser).build());
            requireResendAllowed(emailOtp.getLastSentAt());
            String otp = OtpUtils.generateOtp();
            LocalDateTime now = DateTimeUtils.nowVietnam();
            emailOtp.setOtpHash(passwordEncoder.encode(otp));
            emailOtp.setExpireAt(now.plusMinutes(5));
            emailOtp.setAttempts(0);
            emailOtp.setLastSentAt(now);
            emailOtpRepository.saveAndFlush(emailOtp);
            emailService.sendOtpEmail(normalizedEmail, otp);
            return;
        }

        PendingRegistration pending = pendingRegistrationRepository.findLockedByEmail(normalizedEmail)
                .orElseThrow(() -> new AppException(ErrorCode.USER_NOT_FOUND));
        requireResendAllowed(pending.getLastSentAt());
        sendPendingOtp(pending);
    }

    private void sendPendingOtp(PendingRegistration pending) {
        String otp = OtpUtils.generateOtp();
        LocalDateTime now = DateTimeUtils.nowVietnam();
        pending.setOtpHash(passwordEncoder.encode(otp));
        pending.setExpireAt(now.plusMinutes(5));
        pending.setAttempts(0);
        pending.setLastSentAt(now);
        pendingRegistrationRepository.saveAndFlush(pending);
        emailService.sendOtpEmail(pending.getEmail(), otp);
    }

    private void verifyLegacyOtp(User user, String otp) {
        if (user.isEmailVerified()) {
            return;
        }
        EmailOtp emailOtp = emailOtpRepository.findByUser(user)
                .orElseThrow(() -> new AppException(ErrorCode.OTP_NOT_FOUND));
        requireValidOtpWindow(emailOtp.getExpireAt(), emailOtp.getAttempts());
        if (!passwordEncoder.matches(otp, emailOtp.getOtpHash())) {
            emailOtp.setAttempts(emailOtp.getAttempts() + 1);
            emailOtpRepository.save(emailOtp);
            throw new AppException(ErrorCode.OTP_INVALID);
        }
        user.setEmailVerified(true);
        userRepository.save(user);
        emailOtpRepository.delete(emailOtp);
    }

    private void requireValidOtpWindow(LocalDateTime expireAt, int attempts) {
        if (!expireAt.isAfter(DateTimeUtils.nowVietnam())) {
            throw new AppException(ErrorCode.OTP_EXPIRE);
        }
        if (attempts >= 5) {
            throw new AppException(ErrorCode.OTP_MANY_ATTEMPTS);
        }
    }

    private void requireResendAllowed(LocalDateTime lastSentAt) {
        if (lastSentAt != null && lastSentAt.plusSeconds(60).isAfter(DateTimeUtils.nowVietnam())) {
            throw new AppException(ErrorCode.OTP_RESEND);
        }
    }
}
