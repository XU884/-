package com.jxust.grade.controller;

import com.jxust.grade.common.BizException;
import com.jxust.grade.common.Result;
import com.jxust.grade.entity.Clazz;
import com.jxust.grade.entity.College;
import com.jxust.grade.entity.Course;
import com.jxust.grade.entity.Major;
import com.jxust.grade.entity.Semester;
import com.jxust.grade.repo.ClazzRepository;
import com.jxust.grade.repo.CollegeRepository;
import com.jxust.grade.repo.CourseRepository;
import com.jxust.grade.repo.MajorRepository;
import com.jxust.grade.repo.SemesterRepository;
import com.jxust.grade.repo.StudentRepository;
import com.jxust.grade.repo.TeachingRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 管理员基础数据管理：学院 / 专业 / 班级 / 课程 / 学期
 */
@RestController
@RequestMapping("/api/admin")
@RequiredArgsConstructor
public class AdminBaseController {

    private final CollegeRepository collegeRepository;
    private final MajorRepository majorRepository;
    private final ClazzRepository clazzRepository;
    private final CourseRepository courseRepository;
    private final SemesterRepository semesterRepository;
    private final StudentRepository studentRepository;
    private final TeachingRepository teachingRepository;

    // ---------- 学院 ----------
    @GetMapping("/colleges")
    public Result<List<College>> colleges() {
        return Result.ok(collegeRepository.findAllByOrderByIdAsc());
    }

    @PostMapping("/colleges")
    public Result<Void> createCollege(@RequestBody College college) {
        if (isBlank(college.getName())) throw new BizException("学院名称不能为空");
        if (collegeRepository.existsByName(college.getName().trim())) throw new BizException("学院名称已存在");
        college.setId(null);
        college.setName(college.getName().trim());
        collegeRepository.save(college);
        return Result.ok();
    }

    @PutMapping("/colleges/{id}")
    public Result<Void> updateCollege(@PathVariable Long id, @RequestBody College college) {
        College db = collegeRepository.findById(id).orElseThrow(() -> new BizException("学院不存在"));
        if (isBlank(college.getName())) throw new BizException("学院名称不能为空");
        db.setName(college.getName().trim());
        db.setDean(college.getDean());
        collegeRepository.save(db);
        return Result.ok();
    }

    @DeleteMapping("/colleges/{id}")
    public Result<Void> deleteCollege(@PathVariable Long id) {
        if (majorRepository.countByCollegeId(id) > 0) throw new BizException("该学院下存在专业，无法删除");
        collegeRepository.deleteById(id);
        return Result.ok();
    }

    // ---------- 专业 ----------
    @GetMapping("/majors")
    public Result<List<Major>> majors() {
        return Result.ok(majorRepository.findAllByOrderByIdAsc());
    }

    @PostMapping("/majors")
    public Result<Void> createMajor(@RequestBody Major major) {
        validateMajor(major);
        major.setId(null);
        majorRepository.save(major);
        return Result.ok();
    }

    @PutMapping("/majors/{id}")
    public Result<Void> updateMajor(@PathVariable Long id, @RequestBody Major major) {
        Major db = majorRepository.findById(id).orElseThrow(() -> new BizException("专业不存在"));
        validateMajor(major);
        db.setName(major.getName().trim());
        db.setCollegeId(major.getCollegeId());
        majorRepository.save(db);
        return Result.ok();
    }

    @DeleteMapping("/majors/{id}")
    public Result<Void> deleteMajor(@PathVariable Long id) {
        if (clazzRepository.countByMajorId(id) > 0) throw new BizException("该专业下存在班级，无法删除");
        majorRepository.deleteById(id);
        return Result.ok();
    }

    // ---------- 班级 ----------
    @GetMapping("/classes")
    public Result<List<Clazz>> classes() {
        return Result.ok(clazzRepository.findAllByOrderByIdAsc());
    }

    @PostMapping("/classes")
    public Result<Void> createClazz(@RequestBody Clazz clazz) {
        validateClazz(clazz);
        clazz.setId(null);
        clazzRepository.save(clazz);
        return Result.ok();
    }

    @PutMapping("/classes/{id}")
    public Result<Void> updateClazz(@PathVariable Long id, @RequestBody Clazz clazz) {
        Clazz db = clazzRepository.findById(id).orElseThrow(() -> new BizException("班级不存在"));
        validateClazz(clazz);
        db.setName(clazz.getName().trim());
        db.setMajorId(clazz.getMajorId());
        db.setGradeYear(clazz.getGradeYear());
        db.setCounselor(clazz.getCounselor());
        clazzRepository.save(db);
        return Result.ok();
    }

    @DeleteMapping("/classes/{id}")
    public Result<Void> deleteClazz(@PathVariable Long id) {
        if (studentRepository.countByClazzId(id) > 0) throw new BizException("该班级下存在学生，无法删除");
        clazzRepository.deleteById(id);
        return Result.ok();
    }

    // ---------- 课程 ----------
    @GetMapping("/courses")
    public Result<List<Course>> courses() {
        return Result.ok(courseRepository.findAllByOrderByCodeAsc());
    }

    @PostMapping("/courses")
    public Result<Void> createCourse(@RequestBody Course course) {
        validateCourse(course);
        course.setId(null);
        courseRepository.save(course);
        return Result.ok();
    }

    @PutMapping("/courses/{id}")
    public Result<Void> updateCourse(@PathVariable Long id, @RequestBody Course course) {
        Course db = courseRepository.findById(id).orElseThrow(() -> new BizException("课程不存在"));
        validateCourse(course);
        db.setCode(course.getCode().trim());
        db.setName(course.getName().trim());
        db.setCredit(course.getCredit());
        db.setHours(course.getHours());
        db.setCourseType(course.getCourseType());
        db.setExamType(course.getExamType());
        db.setCollegeId(course.getCollegeId());
        courseRepository.save(db);
        return Result.ok();
    }

    @DeleteMapping("/courses/{id}")
    public Result<Void> deleteCourse(@PathVariable Long id) {
        if (!teachingRepository.findByCourseIdIn(List.of(id)).isEmpty()) {
            throw new BizException("该课程存在开课记录，无法删除");
        }
        courseRepository.deleteById(id);
        return Result.ok();
    }

    // ---------- 学期 ----------
    @GetMapping("/semesters")
    public Result<List<Semester>> semesters() {
        return Result.ok(semesterRepository.findAllByOrderByIdAsc());
    }

    @PostMapping("/semesters")
    public Result<Void> createSemester(@RequestBody Semester semester) {
        if (isBlank(semester.getName())) throw new BizException("学期名称不能为空");
        semester.setId(null);
        semesterRepository.save(semester);
        applyCurrent(semester);
        return Result.ok();
    }

    @PutMapping("/semesters/{id}")
    public Result<Void> updateSemester(@PathVariable Long id, @RequestBody Semester semester) {
        Semester db = semesterRepository.findById(id).orElseThrow(() -> new BizException("学期不存在"));
        if (isBlank(semester.getName())) throw new BizException("学期名称不能为空");
        db.setName(semester.getName().trim());
        db.setStartDate(semester.getStartDate());
        db.setEndDate(semester.getEndDate());
        db.setIsCurrent(Boolean.TRUE.equals(semester.getIsCurrent()));
        semesterRepository.save(db);
        applyCurrent(db);
        return Result.ok();
    }

    @DeleteMapping("/semesters/{id}")
    public Result<Void> deleteSemester(@PathVariable Long id) {
        if (!teachingRepository.findBySemesterId(id).isEmpty()) {
            throw new BizException("该学期存在开课记录，无法删除");
        }
        semesterRepository.deleteById(id);
        return Result.ok();
    }

    @Transactional
    void applyCurrent(Semester target) {
        if (Boolean.TRUE.equals(target.getIsCurrent())) {
            semesterRepository.findAll().stream()
                    .filter(s -> Boolean.TRUE.equals(s.getIsCurrent()) && !s.getId().equals(target.getId()))
                    .forEach(s -> {
                        s.setIsCurrent(false);
                        semesterRepository.save(s);
                    });
        }
    }

    private void validateMajor(Major major) {
        if (isBlank(major.getName())) throw new BizException("专业名称不能为空");
        if (major.getCollegeId() == null) throw new BizException("请选择所属学院");
        collegeRepository.findById(major.getCollegeId()).orElseThrow(() -> new BizException("学院不存在"));
        major.setName(major.getName().trim());
    }

    private void validateClazz(Clazz clazz) {
        if (isBlank(clazz.getName())) throw new BizException("班级名称不能为空");
        if (clazz.getMajorId() == null) throw new BizException("请选择所属专业");
        if (clazz.getGradeYear() == null) throw new BizException("请填写年级");
        majorRepository.findById(clazz.getMajorId()).orElseThrow(() -> new BizException("专业不存在"));
        clazz.setName(clazz.getName().trim());
    }

    private void validateCourse(Course course) {
        if (isBlank(course.getCode())) throw new BizException("课程编号不能为空");
        if (isBlank(course.getName())) throw new BizException("课程名称不能为空");
        if (course.getCredit() == null) throw new BizException("请填写学分");
        if (course.getHours() == null) throw new BizException("请填写学时");
        if (course.getCollegeId() == null) throw new BizException("请选择开课学院");
        course.setCode(course.getCode().trim());
        course.setName(course.getName().trim());
        course.setCourseType(course.getCourseType() == null ? "必修" : course.getCourseType());
        course.setExamType(course.getExamType() == null ? "考试" : course.getExamType());
    }

    private boolean isBlank(String s) {
        return s == null || s.isBlank();
    }
}
