package com.jxust.grade.repo;

import com.jxust.grade.entity.Course;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface CourseRepository extends JpaRepository<Course, Long> {

    List<Course> findAllByOrderByCodeAsc();

    List<Course> findByCollegeIdOrderByCodeAsc(Long collegeId);

    List<Course> findByIdInOrderByCodeAsc(java.util.Collection<Long> ids);
}
