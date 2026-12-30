package com.jxust.grade.repo;

import com.jxust.grade.entity.Teaching;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;

public interface TeachingRepository extends JpaRepository<Teaching, Long> {

    List<Teaching> findByTeacherId(Long teacherId);

    List<Teaching> findByClazzId(Long clazzId);

    List<Teaching> findBySemesterId(Long semesterId);

    List<Teaching> findAllByOrderByIdAsc();

    List<Teaching> findByCourseIdIn(Collection<Long> courseIds);

    long countByTeacherId(Long teacherId);

    boolean existsByCourseIdAndClazzIdAndSemesterId(Long courseId, Long clazzId, Long semesterId);
}
