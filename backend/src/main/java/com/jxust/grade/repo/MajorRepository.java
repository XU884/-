package com.jxust.grade.repo;

import com.jxust.grade.entity.Major;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;

public interface MajorRepository extends JpaRepository<Major, Long> {

    List<Major> findByCollegeIdOrderByIdAsc(Long collegeId);

    List<Major> findByCollegeIdInOrderByIdAsc(Collection<Long> collegeIds);

    List<Major> findAllByOrderByIdAsc();

    long countByCollegeId(Long collegeId);

    boolean existsByCollegeIdAndName(Long collegeId, String name);
}
