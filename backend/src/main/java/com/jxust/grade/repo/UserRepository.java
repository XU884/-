package com.jxust.grade.repo;

import com.jxust.grade.entity.User;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface UserRepository extends JpaRepository<User, Long> {

    Optional<User> findByUsername(String username);

    boolean existsByUsername(String username);

    long countByRole(String role);

    List<User> findByRole(String role);

    List<User> findByIdIn(Collection<Long> ids);

    @Query("select u from User u where (:role is null or u.role = :role) " +
            "and (:kw is null or :kw = '' or u.username like concat('%', :kw, '%') or u.realName like concat('%', :kw, '%'))")
    Page<User> search(@Param("role") String role, @Param("kw") String kw, Pageable pageable);
}
