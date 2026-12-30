package com.jxust.grade.service;

import com.jxust.grade.common.BizException;
import com.jxust.grade.dto.PageVO;
import com.jxust.grade.dto.UserRowVO;
import com.jxust.grade.dto.UserSaveRequest;
import com.jxust.grade.entity.Clazz;
import com.jxust.grade.entity.College;
import com.jxust.grade.entity.Major;
import com.jxust.grade.entity.Student;
import com.jxust.grade.entity.Teacher;
import com.jxust.grade.entity.User;
import com.jxust.grade.repo.ClazzRepository;
import com.jxust.grade.repo.CollegeRepository;
import com.jxust.grade.repo.MajorRepository;
import com.jxust.grade.repo.ScoreRepository;
import com.jxust.grade.repo.StudentRepository;
import com.jxust.grade.repo.TeacherRepository;
import com.jxust.grade.repo.TeachingRepository;
import com.jxust.grade.repo.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 管理员用户管理服务（学生/教师/管理员的增删改查）
 */
@Service
@RequiredArgsConstructor
public class UserManageService {

    private static final Set<String> ROLES = Set.of("ADMIN", "TEACHER", "STUDENT");
    private static final DateTimeFormatter FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");

    private final UserRepository userRepository;
    private final StudentRepository studentRepository;
    private final TeacherRepository teacherRepository;
    private final ClazzRepository clazzRepository;
    private final MajorRepository majorRepository;
    private final CollegeRepository collegeRepository;
    private final TeachingRepository teachingRepository;
    private final ScoreRepository scoreRepository;
    private final PasswordEncoder passwordEncoder;

    public PageVO<UserRowVO> page(String role, String keyword, int page, int size) {
        String r = isBlank(role) ? null : role.trim();
        String kw = isBlank(keyword) ? null : keyword.trim();
        Page<User> result = userRepository.search(r, kw, PageRequest.of(page - 1, size, Sort.by("id")));
        return new PageVO<>(result.getTotalElements(), toRows(result.getContent()));
    }

    private List<UserRowVO> toRows(List<User> users) {
        List<Long> userIds = users.stream().map(User::getId).toList();
        Map<Long, Student> stuMap = studentRepository.findByUserIdIn(userIds).stream()
                .collect(Collectors.toMap(Student::getUserId, Function.identity()));
        Map<Long, Teacher> teaMap = teacherRepository.findByUserIdIn(userIds).stream()
                .collect(Collectors.toMap(Teacher::getUserId, Function.identity()));
        Map<Long, College> collegeMap = collegeRepository.findAll().stream()
                .collect(Collectors.toMap(College::getId, Function.identity()));
        Map<Long, Clazz> clazzMap = clazzRepository.findAll().stream()
                .collect(Collectors.toMap(Clazz::getId, Function.identity()));
        return users.stream().map(u -> {
            College college = u.getCollegeId() == null ? null : collegeMap.get(u.getCollegeId());
            Student stu = stuMap.get(u.getId());
            Teacher tea = teaMap.get(u.getId());
            String clazzName = stu == null ? null : clazzMap.getOrDefault(stu.getClazzId(), new Clazz()).getName();
            return new UserRowVO(u.getId(), u.getUsername(), u.getRealName(), u.getRole(),
                    u.getCollegeId(), college == null ? null : college.getName(),
                    u.getPhone(), u.getEmail(), u.getEnabled(),
                    stu == null ? null : stu.getStudentNo(), clazzName,
                    tea == null ? null : tea.getTeacherNo(), tea == null ? null : tea.getTitle(),
                    stu == null ? null : stu.getGender(),
                    u.getCreatedAt() == null ? null : FMT.format(u.getCreatedAt()));
        }).toList();
    }

    @Transactional
    public void create(UserSaveRequest req) {
        if (isBlank(req.username())) throw new BizException("用户名不能为空");
        if (isBlank(req.realName())) throw new BizException("姓名不能为空");
        String role = isBlank(req.role()) ? "STUDENT" : req.role().trim();
        if (!ROLES.contains(role)) throw new BizException("角色不合法");
        if (userRepository.existsByUsername(req.username().trim())) throw new BizException("用户名已存在");

        User user = new User();
        user.setUsername(req.username().trim());
        String rawPassword = isBlank(req.password()) ? "123456" : req.password();
        user.setPassword(passwordEncoder.encode(rawPassword));
        user.setRealName(req.realName().trim());
        user.setRole(role);
        user.setPhone(req.phone());
        user.setEmail(req.email());
        user.setEnabled(true);
        user.setCreatedAt(LocalDateTime.now());

        switch (role) {
            case "STUDENT" -> {
                if (isBlank(req.studentNo())) throw new BizException("学号不能为空");
                if (req.clazzId() == null) throw new BizException("请选择班级");
                if (studentRepository.findByStudentNo(req.studentNo().trim()).isPresent()) {
                    throw new BizException("学号已存在");
                }
                Clazz clazz = clazzRepository.findById(req.clazzId())
                        .orElseThrow(() -> new BizException("班级不存在"));
                Major major = majorRepository.findById(clazz.getMajorId())
                        .orElseThrow(() -> new BizException("专业不存在"));
                user.setCollegeId(major.getCollegeId());
                userRepository.save(user);
                Student stu = new Student();
                stu.setUserId(user.getId());
                stu.setStudentNo(req.studentNo().trim());
                stu.setClazzId(req.clazzId());
                stu.setGender(req.gender());
                stu.setEnrollYear(clazz.getGradeYear());
                studentRepository.save(stu);
            }
            case "TEACHER" -> {
                if (isBlank(req.teacherNo())) throw new BizException("工号不能为空");
                if (req.collegeId() == null) throw new BizException("请选择所属学院");
                if (teacherRepository.findByTeacherNo(req.teacherNo().trim()).isPresent()) {
                    throw new BizException("工号已存在");
                }
                user.setCollegeId(req.collegeId());
                userRepository.save(user);
                Teacher teacher = new Teacher();
                teacher.setUserId(user.getId());
                teacher.setTeacherNo(req.teacherNo().trim());
                teacher.setTitle(req.title());
                teacherRepository.save(teacher);
            }
            default -> userRepository.save(user);
        }
    }

    @Transactional
    public void update(Long id, UserSaveRequest req) {
        User user = userRepository.findById(id).orElseThrow(() -> new BizException("用户不存在"));
        if (req.role() != null && !req.role().equals(user.getRole())) {
            throw new BizException("角色创建后不可修改");
        }
        if (!isBlank(req.realName())) user.setRealName(req.realName().trim());
        user.setPhone(req.phone());
        user.setEmail(req.email());
        if ("STUDENT".equals(user.getRole())) {
            Student stu = studentRepository.findByUserId(id).orElseThrow(() -> new BizException("学生档案不存在"));
            if (!isBlank(req.studentNo()) && !req.studentNo().equals(stu.getStudentNo())) {
                if (studentRepository.findByStudentNo(req.studentNo().trim()).isPresent()) {
                    throw new BizException("学号已存在");
                }
                stu.setStudentNo(req.studentNo().trim());
            }
            if (req.clazzId() != null && !req.clazzId().equals(stu.getClazzId())) {
                Clazz clazz = clazzRepository.findById(req.clazzId())
                        .orElseThrow(() -> new BizException("班级不存在"));
                Major major = majorRepository.findById(clazz.getMajorId())
                        .orElseThrow(() -> new BizException("专业不存在"));
                stu.setClazzId(req.clazzId());
                stu.setEnrollYear(clazz.getGradeYear());
                user.setCollegeId(major.getCollegeId());
            }
            if (req.gender() != null) stu.setGender(req.gender());
            studentRepository.save(stu);
        }
        if ("TEACHER".equals(user.getRole())) {
            Teacher tea = teacherRepository.findByUserId(id).orElseThrow(() -> new BizException("教师档案不存在"));
            if (!isBlank(req.teacherNo()) && !req.teacherNo().equals(tea.getTeacherNo())) {
                if (teacherRepository.findByTeacherNo(req.teacherNo().trim()).isPresent()) {
                    throw new BizException("工号已存在");
                }
                tea.setTeacherNo(req.teacherNo().trim());
            }
            if (req.title() != null) tea.setTitle(req.title());
            if (req.collegeId() != null) user.setCollegeId(req.collegeId());
            teacherRepository.save(tea);
        }
        userRepository.save(user);
    }

    @Transactional
    public void delete(Long id) {
        User user = userRepository.findById(id).orElseThrow(() -> new BizException("用户不存在"));
        if ("ADMIN".equals(user.getRole()) && userRepository.countByRole("ADMIN") <= 1) {
            throw new BizException("系统至少保留一名管理员");
        }
        if ("TEACHER".equals(user.getRole())) {
            Teacher tea = teacherRepository.findByUserId(id).orElse(null);
            if (tea != null && teachingRepository.countByTeacherId(tea.getId()) > 0) {
                throw new BizException("该教师存在教学任务，请先删除相关开课记录");
            }
            if (tea != null) teacherRepository.delete(tea);
        }
        if ("STUDENT".equals(user.getRole())) {
            Student stu = studentRepository.findByUserId(id).orElse(null);
            if (stu != null) {
                scoreRepository.deleteByStudentId(stu.getId());
                studentRepository.delete(stu);
            }
        }
        userRepository.delete(user);
    }

    public void resetPassword(Long id) {
        User user = userRepository.findById(id).orElseThrow(() -> new BizException("用户不存在"));
        user.setPassword(passwordEncoder.encode("123456"));
        userRepository.save(user);
    }

    public void setEnabled(Long id, Boolean enabled) {
        User user = userRepository.findById(id).orElseThrow(() -> new BizException("用户不存在"));
        if ("ADMIN".equals(user.getRole()) && !Boolean.TRUE.equals(enabled)
                && userRepository.countByRole("ADMIN") <= 1) {
            throw new BizException("系统至少保留一名可用管理员");
        }
        user.setEnabled(Boolean.TRUE.equals(enabled));
        userRepository.save(user);
    }

    private boolean isBlank(String s) {
        return s == null || s.isBlank();
    }
}
