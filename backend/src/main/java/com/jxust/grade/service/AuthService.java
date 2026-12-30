package com.jxust.grade.service;

import com.jxust.grade.common.BizException;
import com.jxust.grade.dto.LoginRequest;
import com.jxust.grade.dto.LoginResponse;
import com.jxust.grade.dto.PasswordRequest;
import com.jxust.grade.dto.UserInfo;
import com.jxust.grade.entity.Clazz;
import com.jxust.grade.entity.College;
import com.jxust.grade.entity.Student;
import com.jxust.grade.entity.Teacher;
import com.jxust.grade.entity.User;
import com.jxust.grade.repo.ClazzRepository;
import com.jxust.grade.repo.CollegeRepository;
import com.jxust.grade.repo.StudentRepository;
import com.jxust.grade.repo.TeacherRepository;
import com.jxust.grade.repo.UserRepository;
import com.jxust.grade.security.CurrentUser;
import com.jxust.grade.security.JwtUtil;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

/**
 * 认证服务：登录、当前用户信息、修改密码
 */
@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserRepository userRepository;
    private final StudentRepository studentRepository;
    private final TeacherRepository teacherRepository;
    private final ClazzRepository clazzRepository;
    private final CollegeRepository collegeRepository;
    private final JwtUtil jwtUtil;
    private final PasswordEncoder passwordEncoder;

    public LoginResponse login(LoginRequest req) {
        User user = userRepository.findByUsername(req.username().trim())
                .orElseThrow(() -> new BizException("用户名或密码错误"));
        if (!passwordEncoder.matches(req.password(), user.getPassword())) {
            throw new BizException("用户名或密码错误");
        }
        if (!Boolean.TRUE.equals(user.getEnabled())) {
            throw new BizException("账号已被禁用，请联系管理员");
        }
        String token = jwtUtil.generate(user.getId(), user.getUsername(), user.getRole());
        return new LoginResponse(token, buildUserInfo(user));
    }

    public UserInfo me() {
        return buildUserInfo(CurrentUser.get());
    }

    public void changePassword(PasswordRequest req) {
        User user = userRepository.findById(CurrentUser.get().getId())
                .orElseThrow(() -> new BizException("用户不存在"));
        if (!passwordEncoder.matches(req.oldPassword(), user.getPassword())) {
            throw new BizException("原密码错误");
        }
        if (req.newPassword().length() < 6) {
            throw new BizException("新密码长度不能少于 6 位");
        }
        user.setPassword(passwordEncoder.encode(req.newPassword()));
        userRepository.save(user);
    }

    private UserInfo buildUserInfo(User user) {
        String collegeName = null;
        if (user.getCollegeId() != null) {
            collegeName = collegeRepository.findById(user.getCollegeId()).map(College::getName).orElse(null);
        }
        String studentNo = null, clazzName = null, gender = null, teacherNo = null, title = null;
        if ("STUDENT".equals(user.getRole())) {
            Student stu = studentRepository.findByUserId(user.getId()).orElse(null);
            if (stu != null) {
                studentNo = stu.getStudentNo();
                gender = stu.getGender();
                clazzName = clazzRepository.findById(stu.getClazzId()).map(Clazz::getName).orElse(null);
            }
        } else if ("TEACHER".equals(user.getRole())) {
            Teacher teacher = teacherRepository.findByUserId(user.getId()).orElse(null);
            if (teacher != null) {
                teacherNo = teacher.getTeacherNo();
                title = teacher.getTitle();
            }
        }
        return new UserInfo(user.getId(), user.getUsername(), user.getRealName(), user.getRole(),
                user.getCollegeId(), collegeName, studentNo, clazzName, teacherNo, title, gender,
                user.getPhone(), user.getEmail());
    }
}
