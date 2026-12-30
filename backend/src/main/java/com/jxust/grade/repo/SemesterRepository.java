package com.jxust.grade.repo;

import com.jxust.grade.entity.Semester;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface SemesterRepository extends JpaRepository<Semester, Long> {

    List<Semester> findAllByOrderByIdAsc();

    Optional<Semester> findFirstByIsCurrentTrue();
}
