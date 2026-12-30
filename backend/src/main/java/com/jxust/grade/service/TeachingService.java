package com.jxust.grade.service;

import com.jxust.grade.common.BizException;
import com.jxust.grade.dto.TeachingSaveRequest;
import com.jxust.grade.dto.TeachingVO;
import com.jxust.grade.entity.Clazz;
import com.jxust.grade.entity.Course;
import com.jxust.grade.entity.Semester;
import com.jxust.grade.entity.Teacher;
import com.jxust.grade.entity.Teaching;
import com.jxust.grade.entity.User;
import com.jxust.grade.repo.ClazzRepository;
import com.jxust.grade.repo.CourseRepository;
import com.jxust.grade.repo.ScoreRepository;
import com.jxust.grade.repo.SemesterRepository;
import com.jxust.grade.repo.StudentRepository;
import com.jxust.grade.repo.TeacherRepository;
import com.jxust.grade.repo.TeachingRepository;
import com.jxust.grade.repo.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 教学任务（开课）管理服务
 */
@Service
@RequiredArgsConstructor
public class TeachingService {

    private final TeachingRepository teachingRepository;
    private final ScoreRepository scoreRepository;
    private final CourseRepository courseRepository;
    private final TeacherRepository teacherRepository;
    private final ClazzRepository clazzRepository;
    private final SemesterRepository semesterRepository;
    private final StudentRepository studentRepository;
    private final UserRepository userRepository;

    public List<TeachingVO> list(Long semesterId, Long courseId) {
        List<Teaching> teachings = teachingRepository.findAllByOrderByIdAsc().stream()
                .filter(t -> semesterId == null || t.getSemesterId().equals(semesterId))
                .filter(t -> courseId == null || t.getCourseId().equals(courseId))
                .toList();
        return toVOs(teachings);
    }

    public List<TeachingVO> myTeachings() {
        Teacher teacher = teacherRepository.findByUserId(
                        com.jxust.grade.security.CurrentUser.get().getId())
                .orElseThrow(() -> new BizException("教师档案不存在"));
        return toVOs(teachingRepository.findByTeacherId(teacher.getId()));
    }

    private List<TeachingVO> toVOs(List<Teaching> teachings) {
        Map<Long, Course> courseMap = courseRepository.findAll().stream()
                .collect(Collectors.toMap(Course::getId, Function.identity()));
        Map<Long, Clazz> clazzMap = clazzRepository.findAll().stream()
                .collect(Collectors.toMap(Clazz::getId, Function.identity()));
        Map<Long, Semester> semMap = semesterRepository.findAll().stream()
                .collect(Collectors.toMap(Semester::getId, Function.identity()));
        Map<Long, Teacher> teacherMap = teacherRepository.findAll().stream()
                .collect(Collectors.toMap(Teacher::getId, Function.identity()));
        Map<Long, User> teaUserMap = userRepository.findByRole("TEACHER").stream()
                .collect(Collectors.toMap(User::getId, Function.identity()));
        Map<Long, Integer> scoreCounts = scoreRepository.findByTeachingIdIn(
                        teachings.stream().map(Teaching::getId).toList()).stream()
                .collect(Collectors.groupingBy(score -> score.getTeachingId(),
                        Collectors.collectingAndThen(Collectors.counting(), Long::intValue)));
        return teachings.stream().map(t -> {
            Course c = courseMap.get(t.getCourseId());
            Clazz clazz = clazzMap.get(t.getClazzId());
            Semester sem = semMap.get(t.getSemesterId());
            Teacher tea = teacherMap.get(t.getTeacherId());
            User teaUser = tea == null ? null : teaUserMap.get(tea.getUserId());
            int studentCount = clazz == null ? 0
                    : (int) studentRepository.countByClazzId(clazz.getId());
            return new TeachingVO(t.getId(), t.getCourseId(),
                    c == null ? "" : c.getCode(), c == null ? "" : c.getName(),
                    c == null ? null : c.getCredit(), c == null ? "" : c.getCourseType(),
                    c == null ? "" : c.getExamType(),
                    t.getTeacherId(), tea == null ? "" : tea.getTeacherNo(),
                    teaUser == null ? "" : teaUser.getRealName(), tea == null ? "" : tea.getTitle(),
                    t.getClazzId(), clazz == null ? "" : clazz.getName(),
                    t.getSemesterId(), sem == null ? "" : sem.getName(),
                    t.getUsualWeight(), t.getExpWeight(), t.getFinalWeight(),
                    t.getStatus(), studentCount, scoreCounts.getOrDefault(t.getId(), 0));
        }).toList();
    }

    @Transactional
    public void create(TeachingSaveRequest req) {
        validate(req, null);
        Teaching teaching = new Teaching();
        teaching.setCourseId(req.courseId());
        teaching.setTeacherId(req.teacherId());
        teaching.setClazzId(req.clazzId());
        teaching.setSemesterId(req.semesterId());
        applyWeights(teaching, req);
        teaching.setStatus("OPEN");
        teachingRepository.save(teaching);
    }

    @Transactional
    public void update(Long id, TeachingSaveRequest req) {
        Teaching teaching = teachingRepository.findById(id)
                .orElseThrow(() -> new BizException("教学任务不存在"));
        validate(req, id);
        teaching.setCourseId(req.courseId());
        teaching.setTeacherId(req.teacherId());
        teaching.setClazzId(req.clazzId());
        teaching.setSemesterId(req.semesterId());
        applyWeights(teaching, req);
        teachingRepository.save(teaching);
    }

    @Transactional
    public void delete(Long id) {
        Teaching teaching = teachingRepository.findById(id)
                .orElseThrow(() -> new BizException("教学任务不存在"));
        scoreRepository.deleteByTeachingId(id);
        teachingRepository.delete(teaching);
    }

    private void validate(TeachingSaveRequest req, Long excludeId) {
        if (req.courseId() == null) throw new BizException("请选择课程");
        if (req.teacherId() == null) throw new BizException("请选择授课教师");
        if (req.clazzId() == null) throw new BizException("请选择授课班级");
        if (req.semesterId() == null) throw new BizException("请选择学期");
        courseRepository.findById(req.courseId()).orElseThrow(() -> new BizException("课程不存在"));
        teacherRepository.findById(req.teacherId()).orElseThrow(() -> new BizException("教师不存在"));
        clazzRepository.findById(req.clazzId()).orElseThrow(() -> new BizException("班级不存在"));
        semesterRepository.findById(req.semesterId()).orElseThrow(() -> new BizException("学期不存在"));
        if (teachingRepository.existsByCourseIdAndClazzIdAndSemesterId(
                req.courseId(), req.clazzId(), req.semesterId())) {
            Long dupId = teachingRepository.findAll().stream()
                    .filter(t -> t.getCourseId().equals(req.courseId())
                            && t.getClazzId().equals(req.clazzId())
                            && t.getSemesterId().equals(req.semesterId()))
                    .map(Teaching::getId).findFirst().orElse(null);
            if (!dupId.equals(excludeId)) {
                throw new BizException("该课程在此学期已对该班级开课");
            }
        }
        checkWeight(req.usualWeight(), "平时成绩权重");
        checkWeight(req.expWeight(), "实验成绩权重");
        checkWeight(req.finalWeight(), "期末成绩权重");
    }

    private void applyWeights(Teaching teaching, TeachingSaveRequest req) {
        teaching.setUsualWeight(req.usualWeight() == null ? new BigDecimal("0.20") : req.usualWeight());
        teaching.setExpWeight(req.expWeight() == null ? new BigDecimal("0.20") : req.expWeight());
        teaching.setFinalWeight(req.finalWeight() == null ? new BigDecimal("0.60") : req.finalWeight());
    }

    private void checkWeight(BigDecimal weight, String name) {
        if (weight == null) return;
        double w = weight.doubleValue();
        if (w < 0 || w > 1) {
            throw new BizException(name + "必须在 0-1 之间");
        }
    }
}
