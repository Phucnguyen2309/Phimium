package com.be;

import com.be.entity.Activity;
import com.be.entity.ActivityDeparture;
import com.be.entity.Registration;
import com.be.entity.User;
import com.be.enums.ActivityStatus;
import com.be.enums.CheckInStatus;
import com.be.enums.DepartureStatus;
import com.be.enums.RegistrationStatus;
import com.be.enums.TourType;
import com.be.repository.RegistrationRepository;
import com.be.scheduler.ActivityScheduler;
import com.be.service.StatusSchedulerService;
import com.be.service.impl.StatusSchedulerServiceImpl;
import com.be.util.DateTimeUtils;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityManagerFactory;
import jakarta.persistence.PersistenceContext;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Import;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;
import org.springframework.jdbc.datasource.embedded.EmbeddedDatabaseBuilder;
import org.springframework.jdbc.datasource.embedded.EmbeddedDatabaseType;
import org.springframework.orm.jpa.JpaTransactionManager;
import org.springframework.orm.jpa.LocalContainerEntityManagerFactoryBean;
import org.springframework.orm.jpa.vendor.HibernateJpaVendorAdapter;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.annotation.EnableTransactionManagement;
import org.springframework.transaction.annotation.Transactional;

import javax.sql.DataSource;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mockStatic;

@SpringJUnitConfig(RegistrationCompletionTests.Config.class)
@Transactional
class RegistrationCompletionTests {
    private static final LocalDateTime NOW = LocalDateTime.of(2026, 12, 3, 18, 0);

    @Autowired private StatusSchedulerService service;
    @Autowired private RegistrationRepository registrations;
    @PersistenceContext private EntityManager entityManager;

    @Test
    void schedulerCompletesEndedBookingsAndPreservesAttendanceAndPayment() {
        for (RegistrationStatus status : List.of(RegistrationStatus.BUDDY_ASSIGNED,
                RegistrationStatus.CONFIRMED, RegistrationStatus.IN_PROGRESS)) {
            for (CheckInStatus attendance : CheckInStatus.values()) {
                Registration registration = registration(status, NOW.minusMinutes(1), true);
                registration.setCheckInStatus(attendance);
            }
        }

        runScheduler();

        assertThat(registrations.findAll()).hasSize(9).allSatisfy(registration -> {
            assertThat(registration.getStatus()).isEqualTo(RegistrationStatus.COMPLETED);
            assertThat(registration.getPaymentConfirmedAt()).isEqualTo(NOW.minusDays(2));
            assertThat(registration.getTotalAmount()).isEqualByComparingTo(BigDecimal.ZERO);
        });
        for (CheckInStatus attendance : CheckInStatus.values()) {
            assertThat(registrations.findAll().stream()
                    .filter(registration -> registration.getCheckInStatus() == attendance)).hasSize(3);
        }
    }

    @Test
    void completesAtExactEndAndCatchesUpPreviousDaysWithoutCompletingFutureSlots() {
        UUID exactEnd = registration(RegistrationStatus.BUDDY_ASSIGNED, NOW, true).getRegistrationId();
        UUID previousDay = registration(RegistrationStatus.IN_PROGRESS,
                NOW.minusDays(1).withHour(23), true).getRegistrationId();
        UUID ongoing = registration(RegistrationStatus.BUDDY_ASSIGNED,
                NOW.plusMinutes(1), true).getRegistrationId();
        UUID future = registration(RegistrationStatus.CONFIRMED,
                NOW.plusDays(1).withHour(10), true).getRegistrationId();

        runScheduler();

        assertStatus(exactEnd, RegistrationStatus.COMPLETED);
        assertStatus(previousDay, RegistrationStatus.COMPLETED);
        assertStatus(ongoing, RegistrationStatus.BUDDY_ASSIGNED);
        assertStatus(future, RegistrationStatus.CONFIRMED);
    }

    @Test
    void leavesUnfulfilledUnpaidReviewCancelledAndCompletedBookingsUnchanged() {
        List<RegistrationStatus> excluded = List.of(RegistrationStatus.WAITING_FOR_BUDDY,
                RegistrationStatus.PENDING_PAYMENT, RegistrationStatus.PAYMENT_REVIEW,
                RegistrationStatus.CANCELLED, RegistrationStatus.COMPLETED);
        List<UUID> excludedIds = excluded.stream()
                .map(status -> registration(status, NOW.minusHours(1), true).getRegistrationId()).toList();
        List<RegistrationStatus> unconfirmed = List.of(RegistrationStatus.BUDDY_ASSIGNED,
                RegistrationStatus.CONFIRMED, RegistrationStatus.IN_PROGRESS);
        List<UUID> unconfirmedIds = unconfirmed.stream()
                .map(status -> registration(status, NOW.minusHours(1), false).getRegistrationId()).toList();

        runScheduler();

        for (int i = 0; i < excluded.size(); i++) assertStatus(excludedIds.get(i), excluded.get(i));
        for (int i = 0; i < unconfirmed.size(); i++) assertStatus(unconfirmedIds.get(i), unconfirmed.get(i));
    }

    @Test
    void skipsCancelledDeparturesAndActivitiesButCompletesClosedDepartures() {
        Registration cancelledDeparture = registration(RegistrationStatus.BUDDY_ASSIGNED, NOW, true);
        cancelledDeparture.getDeparture().setStatus(DepartureStatus.CANCELLED);
        Registration cancelledActivity = registration(RegistrationStatus.CONFIRMED, NOW, true);
        cancelledActivity.getDeparture().getActivity().setStatus(ActivityStatus.CANCELLED);
        Registration closedDeparture = registration(RegistrationStatus.IN_PROGRESS, NOW, true);
        closedDeparture.getDeparture().setStatus(DepartureStatus.CLOSED);
        Registration completedActivity = registration(RegistrationStatus.BUDDY_ASSIGNED, NOW, true);
        completedActivity.getDeparture().getActivity().setStatus(ActivityStatus.COMPLETED);

        runScheduler();

        assertStatus(cancelledDeparture.getRegistrationId(), RegistrationStatus.BUDDY_ASSIGNED);
        assertStatus(cancelledActivity.getRegistrationId(), RegistrationStatus.CONFIRMED);
        assertStatus(closedDeparture.getRegistrationId(), RegistrationStatus.COMPLETED);
        assertStatus(completedActivity.getRegistrationId(), RegistrationStatus.COMPLETED);
    }

    @Test
    void repeatedRunsDoNotUpdateAlreadyCompletedBookings() {
        UUID id = registration(RegistrationStatus.BUDDY_ASSIGNED, NOW, true).getRegistrationId();

        runScheduler();
        runScheduler();

        assertStatus(id, RegistrationStatus.COMPLETED);
        assertThat(registrations.completeEndedRegistrations(NOW.toLocalDate(), NOW.toLocalTime())).isZero();
    }

    private void runScheduler() {
        try (var time = mockStatic(DateTimeUtils.class)) {
            time.when(DateTimeUtils::nowVietnam).thenReturn(NOW);
            new ActivityScheduler(service).updateStatusToOngoing();
        }
    }

    private void assertStatus(UUID id, RegistrationStatus expected) {
        assertThat(registrations.findById(id).orElseThrow().getStatus()).isEqualTo(expected);
    }

    private Registration registration(RegistrationStatus status, LocalDateTime end, boolean confirmed) {
        User user = User.builder().email(UUID.randomUUID() + "@example.com").build();
        entityManager.persist(user);
        Activity activity = Activity.builder().title("Tour").activityType(TourType.FOODTOUR)
                .locationName("Ho Chi Minh City").address("Test address").createdBy(user)
                .minimumParticipants(1).maximumParticipants(6).status(ActivityStatus.PUBLISHED).build();
        entityManager.persist(activity);
        ActivityDeparture departure = ActivityDeparture.builder().activity(activity)
                .departureDate(end.toLocalDate()).startTime(end.toLocalTime().minusHours(2))
                .endTime(end.toLocalTime()).capacity(6).build();
        entityManager.persist(departure);
        Registration registration = Registration.builder().user(user).departure(departure)
                .adultCount(1).childCount(0).subtotal(BigDecimal.ZERO).discountAmount(BigDecimal.ZERO)
                .totalAmount(BigDecimal.ZERO).status(status).checkInStatus(CheckInStatus.NOT_YET)
                .paymentConfirmedAt(confirmed ? NOW.minusDays(2) : null).build();
        entityManager.persist(registration);
        return registration;
    }

    @Configuration
    @EnableTransactionManagement
    @EnableJpaRepositories(basePackageClasses = RegistrationRepository.class)
    @Import(StatusSchedulerServiceImpl.class)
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
    }
}
