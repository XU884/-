package com.jxust.grade.repo;

import com.jxust.grade.entity.Student;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface StudentRepository extends JpaRepository<Student, Long> {

    Optional<Student> findByUserId(Long userId);

    List<Student> findByUserIdIn(Collection<Long> userIds);

    List<Student> findByIdIn(Collection<Long> ids);

    Optional<Student> findByStudentNo(String studentNo);

    List<Student> findByClazzIdOrderByStudentNoAsc(Long clazzId);

    List<Student> findByClazzIdInOrderByStudentNoAsc(Collection<Long> clazzIds);

    long countByClazzId(Long clazzId);
}
