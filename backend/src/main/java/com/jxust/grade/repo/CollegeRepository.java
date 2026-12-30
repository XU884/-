package com.jxust.grade.repo;

import com.jxust.grade.entity.College;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface CollegeRepository extends JpaRepository<College, Long> {

    List<College> findAllByOrderByIdAsc();

    boolean existsByName(String name);
}
