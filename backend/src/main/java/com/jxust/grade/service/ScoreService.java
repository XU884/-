package com.jxust.grade.service;

import com.jxust.grade.common.BizException;
import com.jxust.grade.dto.AdminScoreRow;
import com.jxust.grade.dto.GpaTrendRow;
import com.jxust.grade.dto.MakeupScoreItemRequest;
import com.jxust.grade.dto.MakeupScoreSaveRequest;
import com.jxust.grade.dto.PageVO;
import com.jxust.grade.dto.ScheduleRow;
import com.jxust.grade.dto.ScoreEntryRow;
import com.jxust.grade.dto.ScoreItemRequest;
import com.jxust.grade.dto.ScoreSaveRequest;
import com.jxust.grade.dto.StatusRequest;
import com.jxust.grade.dto.StudentScoreResult;
import com.jxust.grade.dto.StudentScoreRow;
import com.jxust.grade.dto.TeacherStatsVO;
import com.jxust.grade.entity.Clazz;
import com.jxust.grade.entity.Course;
import com.jxust.grade.entity.Major;
import com.jxust.grade.entity.Score;
import com.jxust.grade.entity.Semester;
import com.jxust.grade.entity.Student;
import com.jxust.grade.entity.Teacher;
import com.jxust.grade.entity.Teaching;
import com.jxust.grade.entity.User;
import com.jxust.grade.repo.ClazzRepository;
import com.jxust.grade.repo.CourseRepository;
import com.jxust.grade.repo.MajorRepository;
import com.jxust.grade.repo.ScoreRepository;
import com.jxust.grade.repo.SemesterRepository;
import com.jxust.grade.repo.StudentRepository;
import com.jxust.grade.repo.TeacherRepository;
import com.jxust.grade.repo.TeachingRepository;
import com.jxust.grade.repo.UserRepository;
import com.jxust.grade.security.CurrentUser;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 成绩核心服务：教师录入/发布/统计，学生查询/绩点，管理员总览
 */
@Service
@RequiredArgsConstructor
public class ScoreService {

    private static final Set<String> STATUSES = Set.of("OPEN", "SUBMITTED", "PUBLISHED");

    private final ScoreRepository scoreRepository;
    private final TeachingRepository teachingRepository;
    private final StudentRepository studentRepository;
    private final TeacherRepository teacherRepository;
    private final UserRepository userRepository;
    private final CourseRepository courseRepository;
    private final SemesterRepository semesterRepository;
    private final ClazzRepository clazzRepository;
    private final MajorRepository majorRepository;

    // ==================== 教师端 ====================

    public List<ScoreEntryRow> entryRows(Long teachingId) {
        Teaching teaching = mustOwn(teachingId);
        List<Student> students = studentRepository.findByClazzIdOrderByStudentNoAsc(teaching.getClazzId());
        List<Long> userIds = students.stream().map(Student::getUserId).toList();
        Map<Long, User> userMap = userRepository.findByIdIn(userIds).stream()
                .collect(Collectors.toMap(User::getId, Function.identity()));
        Map<Long, Score> scoreMap = scoreRepository.findByTeachingId(teachingId).stream()
                .collect(Collectors.toMap(Score::getStudentId, Function.identity()));
        return students.stream().map(s -> {
            User u = userMap.get(s.getUserId());
            Score sc = scoreMap.get(s.getId());
            return new ScoreEntryRow(s.getId(), s.getStudentNo(),
                    u == null ? "" : u.getRealName(), s.getGender(),
                    sc == null ? null : sc.getUsualScore(),
                    sc == null ? null : sc.getExpScore(),
                    sc == null ? null : sc.getFinalScore(),
                    sc == null ? null : sc.getTotalScore(),
                    sc == null ? null : sc.getMakeupScore(),
                    sc == null ? null : sc.getRetakeScore());
        }).toList();
    }

    @Transactional
    public void saveScores(Long teachingId, ScoreSaveRequest req) {
        Teaching teaching = mustOwn(teachingId);
        if (!"OPEN".equals(teaching.getStatus())) {
            throw new BizException("当前教学班状态为" + statusText(teaching.getStatus()) + "，成绩不可修改");
        }
        if (req.scores() == null || req.scores().isEmpty()) {
            throw new BizException("提交的成绩列表为空");
        }
        List<Long> studentIds = req.scores().stream().map(ScoreItemRequest::studentId).toList();
        Map<Long, Score> existing = scoreRepository.findByTeachingIdAndStudentIdIn(teachingId, studentIds).stream()
                .collect(Collectors.toMap(Score::getStudentId, Function.identity()));
        long clazzStudentCount = studentRepository.countByClazzId(teaching.getClazzId());
        Set<Long> validIds = studentRepository.findByClazzIdOrderByStudentNoAsc(teaching.getClazzId())
                .stream().map(Student::getId).collect(Collectors.toSet());

        List<Score> toSave = new ArrayList<>();
        for (ScoreItemRequest item : req.scores()) {
            if (!validIds.contains(item.studentId())) {
                throw new BizException("学生不属于该教学班");
            }
            checkRange(item.usualScore(), "平时成绩");
            checkRange(item.expScore(), "实验成绩");
            checkRange(item.finalScore(), "期末成绩");
            if (item.usualScore() == null && item.expScore() == null && item.finalScore() == null) {
                continue;
            }
            Score score = existing.getOrDefault(item.studentId(), new Score());
            if (score.getId() == null) {
                score.setTeachingId(teachingId);
                score.setStudentId(item.studentId());
            }
            score.setUsualScore(item.usualScore());
            score.setExpScore(item.expScore());
            score.setFinalScore(item.finalScore());
            score.setTotalScore(calcTotal(teaching, item));
            score.setUpdatedAt(LocalDateTime.now());
            toSave.add(score);
        }
        scoreRepository.saveAll(toSave);
    }

    @Transactional
    public void changeStatus(Long teachingId, StatusRequest req) {
        Teaching teaching = mustOwn(teachingId);
        String status = req.status();
        if (!STATUSES.contains(status)) {
            throw new BizException("状态不合法");
        }
        if ("PUBLISHED".equals(status)) {
            long clazzCount = studentRepository.countByClazzId(teaching.getClazzId());
            long scoreCount = scoreRepository.findByTeachingId(teachingId).size();
            if (scoreCount < clazzCount) {
                throw new BizException("还有 " + (clazzCount - scoreCount) + " 名学生未录入成绩，无法发布");
            }
        }
        if ("OPEN".equals(status) && "PUBLISHED".equals(teaching.getStatus())) {
            throw new BizException("已发布的成绩不允许退回录入状态");
        }
        teaching.setStatus(status);
        teachingRepository.save(teaching);
    }

    /**
     * 录入补考/重修成绩：仅正考已发布后、且正考总评不及格的学生可录入。
     * 补考及格（≥60）总评按 60 分记载，重修按实际分数记载。
     */
    @Transactional
    public void saveMakeupScores(Long teachingId, MakeupScoreSaveRequest req) {
        Teaching teaching = mustOwn(teachingId);
        if (!"PUBLISHED".equals(teaching.getStatus())) {
            throw new BizException("成绩发布后才能录入补考/重修成绩");
        }
        if (req.scores() == null || req.scores().isEmpty()) {
            throw new BizException("提交的成绩列表为空");
        }
        List<Long> studentIds = req.scores().stream().map(MakeupScoreItemRequest::studentId).toList();
        Map<Long, Score> existing = scoreRepository.findByTeachingIdAndStudentIdIn(teachingId, studentIds).stream()
                .collect(Collectors.toMap(Score::getStudentId, Function.identity()));
        for (MakeupScoreItemRequest item : req.scores()) {
            if (item.makeupScore() == null && item.retakeScore() == null) {
                continue;
            }
            Score score = existing.get(item.studentId());
            if (score == null) {
                throw new BizException("该教学班存在未录入正考成绩的学生，请先完成正考成绩录入");
            }
            if (score.getTotalScore() == null || score.getTotalScore().doubleValue() >= 60) {
                throw new BizException("正考总评及格的学生不需要补考/重修");
            }
            checkRange(item.makeupScore(), "补考成绩");
            checkRange(item.retakeScore(), "重修成绩");
            if (item.makeupScore() != null && item.makeupScore().doubleValue() >= 60
                    && item.retakeScore() != null) {
                throw new BizException("补考已及格的学生不需要重修");
            }
            score.setMakeupScore(item.makeupScore());
            score.setRetakeScore(item.retakeScore());
            score.setUpdatedAt(LocalDateTime.now());
        }
        scoreRepository.saveAll(existing.values());
    }

    /** 有效总评成绩：重修 > 补考（及格按 60 记载）> 正考总评 */
    public static BigDecimal effectiveScore(Score sc) {
        if (sc == null) return null;
        if (sc.getRetakeScore() != null) return sc.getRetakeScore();
        if (sc.getMakeupScore() != null && sc.getTotalScore() != null
                && sc.getTotalScore().doubleValue() < 60) {
            return sc.getMakeupScore().doubleValue() >= 60
                    ? new BigDecimal("60") : sc.getMakeupScore();
        }
        return sc.getTotalScore();
    }

    /** 成绩备注：补考 / 重修 */
    public static String scoreRemark(Score sc) {
        if (sc == null || sc.getTotalScore() == null || sc.getTotalScore().doubleValue() >= 60) return null;
        if (sc.getRetakeScore() != null) return "重修";
        if (sc.getMakeupScore() != null) return "补考";
        return null;
    }

    public TeacherStatsVO stats(Long teachingId) {
        Teaching teaching = mustOwn(teachingId);
        List<Score> scores = scoreRepository.findByTeachingId(teachingId);
        long studentCount = studentRepository.countByClazzId(teaching.getClazzId());
        if (scores.isEmpty()) {
            return new TeacherStatsVO(null, null, null, null, null, 0, (int) studentCount, List.of());
        }
        double avg = scores.stream().map(Score::getTotalScore).filter(java.util.Objects::nonNull)
                .mapToDouble(BigDecimal::doubleValue).average().orElse(0);
        double max = scores.stream().map(Score::getTotalScore).filter(java.util.Objects::nonNull)
                .mapToDouble(BigDecimal::doubleValue).max().orElse(0);
        double min = scores.stream().map(Score::getTotalScore).filter(java.util.Objects::nonNull)
                .mapToDouble(BigDecimal::doubleValue).min().orElse(0);
        long pass = scores.stream().filter(s -> s.getTotalScore() != null
                && s.getTotalScore().doubleValue() >= 60).count();
        long excellent = scores.stream().filter(s -> s.getTotalScore() != null
                && s.getTotalScore().doubleValue() >= 90).count();
        List<TeacherStatsVO.RangeCount> dist = new ArrayList<>();
        long count = scores.size();
        dist.add(new TeacherStatsVO.RangeCount("90-100", countIn(scores, 90, 101)));
        dist.add(new TeacherStatsVO.RangeCount("80-89", countIn(scores, 80, 90)));
        dist.add(new TeacherStatsVO.RangeCount("70-79", countIn(scores, 70, 80)));
        dist.add(new TeacherStatsVO.RangeCount("60-69", countIn(scores, 60, 70)));
        dist.add(new TeacherStatsVO.RangeCount("<60", countIn(scores, 0, 60)));
        return new TeacherStatsVO(round(avg, 2), round(max, 1), round(min, 1),
                round(100.0 * pass / count, 1), round(100.0 * excellent / count, 1),
                (int) count, (int) studentCount, dist);
    }

    // ==================== 学生端 ====================

    public StudentScoreResult myScores(Long semesterId) {
        Student stu = myStudent();
        List<Teaching> allTeachings = teachingRepository.findByClazzId(stu.getClazzId());
        List<Teaching> published = allTeachings.stream()
                .filter(t -> "PUBLISHED".equals(t.getStatus()))
                .filter(t -> semesterId == null || t.getSemesterId().equals(semesterId))
                .toList();
        Map<Long, Course> courseMap = courseRepository.findAll().stream()
                .collect(Collectors.toMap(Course::getId, Function.identity()));
        Map<Long, Semester> semesterMap = semesterRepository.findAll().stream()
                .collect(Collectors.toMap(Semester::getId, Function.identity()));
        List<Score> scores = published.isEmpty() ? List.of()
                : scoreRepository.findByStudentIdAndTeachingIdIn(stu.getId(),
                        published.stream().map(Teaching::getId).toList());
        Map<Long, Score> byTeaching = scores.stream()
                .collect(Collectors.toMap(Score::getTeachingId, Function.identity()));

        List<StudentScoreRow> rows = published.stream().map(t -> {
            Course c = courseMap.get(t.getCourseId());
            Semester sem = semesterMap.get(t.getSemesterId());
            Score sc = byTeaching.get(t.getId());
            BigDecimal total = effectiveScore(sc);
            return new StudentScoreRow(t.getId(), sem == null ? "" : sem.getName(),
                    c == null ? "" : c.getCode(), c == null ? "" : c.getName(),
                    c == null ? null : c.getCredit(), c == null ? "" : c.getCourseType(),
                    c == null ? "" : c.getExamType(),
                    sc == null ? null : sc.getUsualScore(),
                    sc == null ? null : sc.getExpScore(),
                    sc == null ? null : sc.getFinalScore(),
                    total,
                    sc == null ? null : sc.getMakeupScore(),
                    sc == null ? null : sc.getRetakeScore(),
                    pointOf(total), scoreRemark(sc));
        }).toList();

        BigDecimal semesterGpa = gpa(rows, courseMap);
        Map<String, BigDecimal> creditByCode = courseMap.values().stream()
                .collect(Collectors.toMap(Course::getCode, Course::getCredit, (a, b) -> a));
        BigDecimal semesterCredit = rows.stream()
                .map(r -> creditByCode.getOrDefault(r.courseCode(), BigDecimal.ZERO))
                .reduce(BigDecimal.ZERO, BigDecimal::add);

        // 全部学期累计（含本学期）
        List<Teaching> allPublished = allTeachings.stream()
                .filter(t -> "PUBLISHED".equals(t.getStatus())).toList();
        List<Score> allScores = allPublished.isEmpty() ? List.of()
                : scoreRepository.findByStudentIdAndTeachingIdIn(stu.getId(),
                        allPublished.stream().map(Teaching::getId).toList());
        Map<Long, Teaching> allTeachingMap = allPublished.stream()
                .collect(Collectors.toMap(Teaching::getId, Function.identity()));
        BigDecimal totalCredit = BigDecimal.ZERO;
        BigDecimal earnedCredit = BigDecimal.ZERO;
        BigDecimal weightedSum = BigDecimal.ZERO;
        for (Score sc : allScores) {
            BigDecimal effective = effectiveScore(sc);
            if (effective == null) continue;
            Teaching t = allTeachingMap.get(sc.getTeachingId());
            if (t == null) continue;
            Course c = courseMap.get(t.getCourseId());
            if (c == null) continue;
            totalCredit = totalCredit.add(c.getCredit());
            if (effective.doubleValue() >= 60) {
                earnedCredit = earnedCredit.add(c.getCredit());
            }
            BigDecimal point = pointOf(effective);
            weightedSum = weightedSum.add(point.multiply(c.getCredit()));
        }
        BigDecimal totalGpa = totalCredit.compareTo(BigDecimal.ZERO) == 0 ? null
                : weightedSum.divide(totalCredit, 2, RoundingMode.HALF_UP);
        long failed = rows.stream().filter(r -> r.totalScore() != null && r.totalScore().doubleValue() < 60).count();
        return new StudentScoreResult(rows, semesterGpa, totalGpa, semesterCredit,
                totalCredit, earnedCredit, rows.size(), (int) failed);
    }

    public List<GpaTrendRow> gpaTrend() {
        Student stu = myStudent();
        List<Teaching> published = teachingRepository.findByClazzId(stu.getClazzId()).stream()
                .filter(t -> "PUBLISHED".equals(t.getStatus())).toList();
        Map<Long, Course> courseMap = courseRepository.findAll().stream()
                .collect(Collectors.toMap(Course::getId, Function.identity()));
        Map<Long, Semester> semesterMap = semesterRepository.findAll().stream()
                .collect(Collectors.toMap(Semester::getId, Function.identity()));
        List<Score> scores = published.isEmpty() ? List.of()
                : scoreRepository.findByStudentIdAndTeachingIdIn(stu.getId(),
                        published.stream().map(Teaching::getId).toList());
        Map<Long, Teaching> teachingMap = published.stream()
                .collect(Collectors.toMap(Teaching::getId, Function.identity()));

        Map<Long, List<Score>> bySemester = new HashMap<>();
        for (Score sc : scores) {
            Teaching t = teachingMap.get(sc.getTeachingId());
            if (t != null && effectiveScore(sc) != null) {
                bySemester.computeIfAbsent(t.getSemesterId(), k -> new ArrayList<>()).add(sc);
            }
        }
        return bySemester.entrySet().stream()
                .sorted(Map.Entry.comparingByKey())
                .map(e -> {
                    Semester sem = semesterMap.get(e.getKey());
                    BigDecimal creditSum = BigDecimal.ZERO;
                    BigDecimal weighted = BigDecimal.ZERO;
                    for (Score sc : e.getValue()) {
                        Course c = courseMap.get(teachingMap.get(sc.getTeachingId()).getCourseId());
                        if (c == null) continue;
                        creditSum = creditSum.add(c.getCredit());
                        weighted = weighted.add(pointOf(effectiveScore(sc)).multiply(c.getCredit()));
                    }
                    BigDecimal g = creditSum.compareTo(BigDecimal.ZERO) == 0 ? null
                            : weighted.divide(creditSum, 2, RoundingMode.HALF_UP);
                    return new GpaTrendRow(sem == null ? "未知学期" : sem.getName(), g, creditSum);
                }).toList();
    }

    public List<ScheduleRow> mySchedule(Long semesterId) {
        Student stu = myStudent();
        List<Teaching> teachings = teachingRepository.findByClazzId(stu.getClazzId()).stream()
                .filter(t -> semesterId == null || t.getSemesterId().equals(semesterId))
                .toList();
        Map<Long, Course> courseMap = courseRepository.findAll().stream()
                .collect(Collectors.toMap(Course::getId, Function.identity()));
        Map<Long, Semester> semesterMap = semesterRepository.findAll().stream()
                .collect(Collectors.toMap(Semester::getId, Function.identity()));
        Map<Long, Teacher> teacherMap = teacherRepository.findAll().stream()
                .collect(Collectors.toMap(Teacher::getId, Function.identity()));
        Map<Long, User> userMap = userRepository.findByRole("TEACHER").stream()
                .collect(Collectors.toMap(User::getId, Function.identity()));
        Clazz clazz = clazzRepository.findById(stu.getClazzId()).orElse(null);
        return teachings.stream().map(t -> {
            Course c = courseMap.get(t.getCourseId());
            Semester sem = semesterMap.get(t.getSemesterId());
            Teacher tea = teacherMap.get(t.getTeacherId());
            User teaUser = tea == null ? null : userMap.get(tea.getUserId());
            return new ScheduleRow(c == null ? "" : c.getCode(), c == null ? "" : c.getName(),
                    teaUser == null ? "" : teaUser.getRealName(), tea == null ? "" : tea.getTitle(),
                    c == null ? null : c.getCredit(), c == null ? null : c.getHours(),
                    c == null ? "" : c.getCourseType(), c == null ? "" : c.getExamType(),
                    clazz == null ? "" : clazz.getName(), sem == null ? "" : sem.getName());
        }).toList();
    }

    // ==================== 管理员端 ====================

    public PageVO<AdminScoreRow> browse(Long semesterId, Long clazzId, Long courseId, Long collegeId,
                                        String keyword, int page, int size) {
        List<Teaching> teachings = teachingRepository.findAllByOrderByIdAsc().stream()
                .filter(t -> semesterId == null || t.getSemesterId().equals(semesterId))
                .filter(t -> clazzId == null || t.getClazzId().equals(clazzId))
                .filter(t -> courseId == null || t.getCourseId().equals(courseId))
                .collect(Collectors.toList());
        if (collegeId != null) {
            Set<Long> clazzIds = clazzIdsOfCollege(collegeId);
            teachings = teachings.stream().filter(t -> clazzIds.contains(t.getClazzId())).toList();
        }
        Set<Long> studentIdFilter = null;
        if (keyword != null && !keyword.isBlank()) {
            String kw = keyword.trim();
            List<Student> students = studentRepository.findAll();
            Map<Long, User> userMap = userRepository.findByIdIn(
                    students.stream().map(Student::getUserId).toList()).stream()
                    .collect(Collectors.toMap(User::getId, Function.identity()));
            studentIdFilter = students.stream()
                    .filter(s -> s.getStudentNo().contains(kw)
                            || userMap.getOrDefault(s.getUserId(), new User()).getRealName().contains(kw))
                    .map(Student::getId).collect(Collectors.toSet());
            if (studentIdFilter.isEmpty()) {
                return new PageVO<>(0, List.of());
            }
        }
        List<Long> teachingIds = teachings.stream().map(Teaching::getId).toList();
        if (teachingIds.isEmpty()) {
            return new PageVO<>(0, List.of());
        }
        final Set<Long> studentFilter = studentIdFilter;
        Page<Score> scorePage;
        if (studentFilter != null) {
            PageRequest pr = PageRequest.of(0, Integer.MAX_VALUE, Sort.by("id"));
            List<Score> all = scoreRepository.findByTeachingIdIn(teachingIds, pr).getContent().stream()
                    .filter(s -> studentFilter.contains(s.getStudentId())).toList();
            int total = all.size();
            int from = Math.min((page - 1) * size, total);
            int to = Math.min(from + size, total);
            List<Score> content = all.subList(from, to);
            return new PageVO<>(total, toRows(content, teachings));
        }
        scorePage = scoreRepository.findByTeachingIdIn(teachingIds,
                PageRequest.of(page - 1, size, Sort.by(Sort.Direction.DESC, "id")));
        return new PageVO<>(scorePage.getTotalElements(), toRows(scorePage.getContent(), teachings));
    }

    private List<AdminScoreRow> toRows(Collection<Score> scores, Collection<Teaching> teachings) {
        Map<Long, Teaching> teachingMap = teachings.stream()
                .collect(Collectors.toMap(Teaching::getId, Function.identity()));
        List<Long> studentIds = scores.stream().map(Score::getStudentId).distinct().toList();
        Map<Long, Student> stuMap = new HashMap<>();
        if (!studentIds.isEmpty()) {
            for (Student s : studentRepository.findByIdIn(studentIds)) {
                stuMap.put(s.getId(), s);
            }
        }
        Map<Long, User> userMap = stuMap.isEmpty() ? Map.of()
                : userRepository.findByIdIn(stuMap.values().stream().map(Student::getUserId).toList()).stream()
                .collect(Collectors.toMap(User::getId, Function.identity()));
        Map<Long, Clazz> clazzMap = clazzRepository.findAll().stream()
                .collect(Collectors.toMap(Clazz::getId, Function.identity()));
        Map<Long, Course> courseMap = courseRepository.findAll().stream()
                .collect(Collectors.toMap(Course::getId, Function.identity()));
        Map<Long, Semester> semesterMap = semesterRepository.findAll().stream()
                .collect(Collectors.toMap(Semester::getId, Function.identity()));
        return scores.stream().map(sc -> {
            Teaching t = teachingMap.get(sc.getTeachingId());
            Student stu = stuMap.get(sc.getStudentId());
            User u = stu == null ? null : userMap.get(stu.getUserId());
            Clazz clazz = t == null ? null : clazzMap.get(t.getClazzId());
            Course course = t == null ? null : courseMap.get(t.getCourseId());
            Semester sem = t == null ? null : semesterMap.get(t.getSemesterId());
            return new AdminScoreRow(sc.getId(), stu == null ? "" : stu.getStudentNo(),
                    u == null ? "" : u.getRealName(),
                    clazz == null ? "" : clazz.getName(),
                    course == null ? "" : course.getCode(), course == null ? "" : course.getName(),
                    sem == null ? "" : sem.getName(),
                    sc.getUsualScore(), sc.getExpScore(), sc.getFinalScore(), sc.getTotalScore(),
                    t == null ? "" : t.getStatus());
        }).toList();
    }

    // ==================== 内部工具方法 ====================

    private Set<Long> clazzIdsOfCollege(Long collegeId) {
        List<Long> majorIds = majorRepository.findByCollegeIdOrderByIdAsc(collegeId).stream()
                .map(Major::getId).toList();
        return clazzRepository.findByMajorIdInOrderByIdAsc(majorIds).stream()
                .map(Clazz::getId).collect(Collectors.toSet());
    }

    private Teaching mustOwn(Long teachingId) {
        Teacher teacher = teacherRepository.findByUserId(CurrentUser.get().getId())
                .orElseThrow(() -> new BizException("教师档案不存在"));
        Teaching teaching = teachingRepository.findById(teachingId)
                .orElseThrow(() -> new BizException("教学任务不存在"));
        if (!teaching.getTeacherId().equals(teacher.getId())) {
            throw new BizException("无权操作该教学任务");
        }
        return teaching;
    }

    private Student myStudent() {
        return studentRepository.findByUserId(CurrentUser.get().getId())
                .orElseThrow(() -> new BizException("学生档案不存在"));
    }

    private void checkRange(BigDecimal score, String name) {
        if (score != null && (score.doubleValue() < 0 || score.doubleValue() > 100)) {
            throw new BizException(name + "必须在 0-100 之间");
        }
    }

    private BigDecimal calcTotal(Teaching teaching, ScoreItemRequest item) {
        BigDecimal usual = teaching.getUsualWeight().multiply(item.usualScore() == null
                ? BigDecimal.ZERO : item.usualScore());
        BigDecimal exp = teaching.getExpWeight().multiply(item.expScore() == null
                ? BigDecimal.ZERO : item.expScore());
        BigDecimal fin = teaching.getFinalWeight().multiply(item.finalScore() == null
                ? BigDecimal.ZERO : item.finalScore());
        return usual.add(exp).add(fin).setScale(1, RoundingMode.HALF_UP);
    }

    /** 百分制 → 绩点 */
    public static BigDecimal pointOf(BigDecimal total) {
        if (total == null) return null;
        double t = total.doubleValue();
        if (t >= 90) return new BigDecimal("4.0");
        if (t >= 85) return new BigDecimal("3.7");
        if (t >= 82) return new BigDecimal("3.3");
        if (t >= 78) return new BigDecimal("3.0");
        if (t >= 75) return new BigDecimal("2.7");
        if (t >= 72) return new BigDecimal("2.3");
        if (t >= 68) return new BigDecimal("2.0");
        if (t >= 64) return new BigDecimal("1.5");
        if (t >= 60) return new BigDecimal("1.0");
        return BigDecimal.ZERO;
    }

    private BigDecimal gpa(List<StudentScoreRow> rows, Map<Long, Course> courseMap) {
        Map<String, BigDecimal> creditByCode = courseMap.values().stream()
                .collect(Collectors.toMap(Course::getCode, Course::getCredit, (a, b) -> a));
        BigDecimal creditSum = BigDecimal.ZERO;
        BigDecimal weighted = BigDecimal.ZERO;
        for (StudentScoreRow r : rows) {
            BigDecimal credit = creditByCode.getOrDefault(r.courseCode(), BigDecimal.ZERO);
            if (r.totalScore() == null) continue;
            creditSum = creditSum.add(credit);
            weighted = weighted.add(pointOf(r.totalScore()).multiply(credit));
        }
        return creditSum.compareTo(BigDecimal.ZERO) == 0 ? null
                : weighted.divide(creditSum, 2, RoundingMode.HALF_UP);
    }

    private int countIn(List<Score> scores, double low, double high) {
        return (int) scores.stream().filter(s -> s.getTotalScore() != null
                && s.getTotalScore().doubleValue() >= low && s.getTotalScore().doubleValue() < high).count();
    }

    private BigDecimal round(double value, int scale) {
        return BigDecimal.valueOf(value).setScale(scale, RoundingMode.HALF_UP);
    }

    private String statusText(String status) {
        return switch (status) {
            case "OPEN" -> "录入中";
            case "SUBMITTED" -> "已提交";
            case "PUBLISHED" -> "已发布";
            default -> status;
        };
    }
}
