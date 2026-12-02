package com.be.service.impl;

import com.be.repository.ActivityGroupRepository;
import com.be.repository.ActivityRepository;
import com.be.repository.RegistrationRepository;
import com.be.service.StatusSchedulerService;
import com.be.util.DateTimeUtils;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

@Service
@RequiredArgsConstructor
public class StatusSchedulerServiceImpl implements StatusSchedulerService {

    private final ActivityRepository activityRepository;
    private final ActivityGroupRepository activityGroupRepository;
    private final RegistrationRepository registrationRepository;

    @Override
    @Transactional
    public void updateActivityAndGroupStatus() {
        LocalDateTime now = DateTimeUtils.nowVietnam();
        registrationRepository.completeEndedRegistrations(now.toLocalDate(), now.toLocalTime());
//         updateActivitiesToUpcoming(now, now.plusDays(3));
//         updateActivitiesToOngoing(now);
//
//        updateGroupsToOngoing(now);
//
//         updateActivitiesToCompleted(now);
//        updateGroupsToCompleted(now);
    }

//    private void updateGroupsToOngoing(LocalDateTime now) {
//        List<ActivityGroup> groups =
//                activityGroupRepository
//                        .findByStatusAndActivityStartTimeLessThanEqualAndActivityEndTimeAfter(
//                                GroupStatus.READY,
//                                now,
//                                now
//                        );
//
//        for (ActivityGroup group : groups) {
//            group.setStatus(GroupStatus.ONGOING);
//        }
//
//        activityGroupRepository.saveAll(groups);
//    }
//
//    private void updateGroupsToCompleted(LocalDateTime now) {
//        List<ActivityGroup> groups =
//                activityGroupRepository
//                        .findByStatusInAndActivityEndTimeLessThanEqual(
//                                List.of(
//                                        GroupStatus.READY,
//                                        GroupStatus.ONGOING
//                                ),
//                                now
//                        );
//
//        for (ActivityGroup group : groups) {
//            group.setStatus(GroupStatus.COMPLETED);
//        }
//
//        activityGroupRepository.saveAll(groups);
//    }
}
