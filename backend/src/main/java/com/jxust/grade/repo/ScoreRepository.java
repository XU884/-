package com.jxust.grade.repo;

import com.jxust.grade.entity.Score;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;

public interface ScoreRepository extends JpaRepository<Score, Long> {

    List<Score> findByTeachingId(Long teachingId);

    List<Score> findByTeachingIdAndStudentIdIn(Long teachingId, Collection<Long> studentIds);

    List<Score> findByTeachingIdIn(Collection<Long> teachingIds);

    Page<Score> findByTeachingIdIn(Collection<Long> teachingIds, Pageable pageable);

    List<Score> findByStudentIdAndTeachingIdIn(Long studentId, Collection<Long> teachingIds);

    long countByStudentId(Long studentId);

    void deleteByStudentId(Long studentId);

    void deleteByTeachingId(Long teachingId);
}
