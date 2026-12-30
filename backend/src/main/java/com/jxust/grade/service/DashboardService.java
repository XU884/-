package com.jxust.grade.service;

import com.jxust.grade.dto.DashboardStats;
import com.jxust.grade.entity.Clazz;
import com.jxust.grade.entity.College;
import com.jxust.grade.entity.Major;
import com.jxust.grade.entity.Score;
import com.jxust.grade.entity.Semester;
import com.jxust.grade.entity.Student;
import com.jxust.grade.entity.Teaching;
import com.jxust.grade.repo.ClazzRepository;
import com.jxust.grade.repo.CollegeRepository;
import com.jxust.grade.repo.CourseRepository;
import com.jxust.grade.repo.MajorRepository;
import com.jxust.grade.repo.ScoreRepository;
import com.jxust.grade.repo.SemesterRepository;
import com.jxust.grade.repo.StudentRepository;
import com.jxust.grade.repo.TeachingRepository;
import com.jxust.grade.repo.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 管理员仪表盘统计
 */
@Service
@RequiredArgsConstructor
public class DashboardService {

    private final UserRepository userRepository;
    private final StudentRepository studentRepository;
    private final CollegeRepository collegeRepository;
    private final MajorRepository majorRepository;
    private final ClazzRepository clazzRepository;
    private final CourseRepository courseRepository;
    private final TeachingRepository teachingRepository;
    private final SemesterRepository semesterRepository;
    private final ScoreRepository scoreRepository;

    public DashboardStats stats() {
        long studentCount = userRepository.countByRole("STUDENT");
        long teacherCount = userRepository.countByRole("TEACHER");
        long courseCount = courseRepository.count();
        long clazzCount = clazzRepository.count();
        long teachingCount = teachingRepository.count();
        long scoreCount = scoreRepository.count();

        // 各学院学生人数分布
        Map<Long, Clazz> clazzMap = clazzRepository.findAll().stream()
                .collect(Collectors.toMap(Clazz::getId, Function.identity()));
        Map<Long, Major> majorMap = majorRepository.findAll().stream()
                .collect(Collectors.toMap(Major::getId, Function.identity()));
        Map<Long, College> collegeMap = collegeRepository.findAll().stream()
                .collect(Collectors.toMap(College::getId, Function.identity()));
        Map<Long, Long> collegeCounts = new java.util.HashMap<>();
        for (Student stu : studentRepository.findAll()) {
            Clazz clazz = clazzMap.get(stu.getClazzId());
            if (clazz == null) continue;
            Major major = majorMap.get(clazz.getMajorId());
            if (major == null) continue;
            collegeCounts.merge(major.getCollegeId(), 1L, Long::sum);
        }
        List<DashboardStats.NameCount> collegeDist = collegeMap.values().stream()
                .sorted((a, b) -> a.getId().compareTo(b.getId()))
                .map(c -> new DashboardStats.NameCount(c.getName(), collegeCounts.getOrDefault(c.getId(), 0L)))
                .collect(Collectors.toList());

        // 当前学期已发布成绩的分数段分布
        List<DashboardStats.RangeCount> scoreDist = new ArrayList<>();
        List<Long> publishedIds = publishedTeachingIdsOfCurrentSemester();
        List<Score> scores = publishedIds.isEmpty() ? List.of()
                : scoreRepository.findByTeachingIdIn(publishedIds);
        double avg = scores.stream().filter(s -> s.getTotalScore() != null)
                .mapToDouble(s -> s.getTotalScore().doubleValue()).average().orElse(0);
        scoreDist.add(new DashboardStats.RangeCount("90-100", rangeCount(scores, 90, 101)));
        scoreDist.add(new DashboardStats.RangeCount("80-89", rangeCount(scores, 80, 90)));
        scoreDist.add(new DashboardStats.RangeCount("70-79", rangeCount(scores, 70, 80)));
        scoreDist.add(new DashboardStats.RangeCount("60-69", rangeCount(scores, 60, 70)));
        scoreDist.add(new DashboardStats.RangeCount("<60", rangeCount(scores, 0, 60)));

        return new DashboardStats(studentCount, teacherCount, courseCount, clazzCount,
                teachingCount, scoreCount, collegeDist, scoreDist,
                BigDecimal.valueOf(avg).setScale(2, RoundingMode.HALF_UP));
    }

    private List<Long> publishedTeachingIdsOfCurrentSemester() {
        Semester current = semesterRepository.findFirstByIsCurrentTrue().orElse(null);
        if (current == null) return List.of();
        return teachingRepository.findBySemesterId(current.getId()).stream()
                .filter(t -> "PUBLISHED".equals(t.getStatus()))
                .map(Teaching::getId).toList();
    }

    private long rangeCount(List<Score> scores, double low, double high) {
        return scores.stream().filter(s -> s.getTotalScore() != null
                && s.getTotalScore().doubleValue() >= low
                && s.getTotalScore().doubleValue() < high).count();
    }
}
