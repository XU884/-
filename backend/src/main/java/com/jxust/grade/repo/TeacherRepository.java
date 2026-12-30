package com.jxust.grade.repo;

import com.jxust.grade.entity.Teacher;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface TeacherRepository extends JpaRepository<Teacher, Long> {

    Optional<Teacher> findByUserId(Long userId);

    List<Teacher> findByUserIdIn(Collection<Long> userIds);

    Optional<Teacher> findByTeacherNo(String teacherNo);
}
