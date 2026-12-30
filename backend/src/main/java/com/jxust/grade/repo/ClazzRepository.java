package com.jxust.grade.repo;

import com.jxust.grade.entity.Clazz;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;

public interface ClazzRepository extends JpaRepository<Clazz, Long> {

    List<Clazz> findByMajorIdOrderByIdAsc(Long majorId);

    List<Clazz> findByMajorIdInOrderByIdAsc(Collection<Long> majorIds);

    List<Clazz> findAllByOrderByIdAsc();

    long countByMajorId(Long majorId);

    boolean existsByMajorIdAndName(Long majorId, String name);
}
