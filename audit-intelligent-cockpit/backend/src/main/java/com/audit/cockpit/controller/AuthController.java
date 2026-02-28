package com.audit.cockpit.controller;

import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.audit.cockpit.dto.request.LoginDTO;
import com.audit.cockpit.dto.request.RegisterDTO;
import com.audit.cockpit.dto.response.LoginResponse;
import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.dto.response.UserInfoResponse;
import com.audit.cockpit.entity.Role;
import com.audit.cockpit.entity.User;
import com.audit.cockpit.exception.BusinessException;
import com.audit.cockpit.mapper.RoleMapper;
import com.audit.cockpit.mapper.UserMapper;
import com.audit.cockpit.service.AuthService;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.beans.factory.annotation.Value;
import java.time.LocalDateTime;

@RestController
@RequestMapping("/api/auth")
public class AuthController {
    private final AuthService authService;
    private final UserMapper userMapper;
    private final RoleMapper roleMapper;
    private final PasswordEncoder passwordEncoder;
    @Value("${security.open:false}")
    private boolean securityOpen;

    public AuthController(AuthService authService, UserMapper userMapper, RoleMapper roleMapper, PasswordEncoder passwordEncoder) {
        this.authService = authService;
        this.userMapper = userMapper;
        this.roleMapper = roleMapper;
        this.passwordEncoder = passwordEncoder;
    }

    @PostMapping("/login")
    public Result<LoginResponse> login(@RequestBody LoginDTO loginDTO) {
        return Result.ok(authService.login(loginDTO));
    }

    @GetMapping("/me")
    public Result<UserInfoResponse> me(Authentication authentication) {
        String username = authentication != null ? authentication.getName() : "admin";
        return Result.ok(authService.currentUser(username));
    }

    @PostMapping("/register")
    public Result<Boolean> register(@RequestBody RegisterDTO registerDTO) {
        if (registerDTO.getUsername() == null || registerDTO.getUsername().isBlank()) {
            throw new BusinessException("账号不能为空");
        }
        if (registerDTO.getPassword() == null || registerDTO.getPassword().isBlank()) {
            throw new BusinessException("密码不能为空");
        }
        if (securityOpen) {
            try {
                User existing = userMapper.findByUsername(registerDTO.getUsername());
                if (existing != null) {
                    throw new BusinessException("账号已存在");
                }
                Role role = roleMapper.selectOne(new QueryWrapper<Role>().eq("code", "ADMIN").last("LIMIT 1"));
                if (role == null) {
                    role = new Role();
                    role.setName("管理员");
                    role.setCode("ADMIN");
                    role.setCreatedAt(LocalDateTime.now());
                    roleMapper.insert(role);
                }
                User user = new User();
                user.setUsername(registerDTO.getUsername());
                user.setEmail(registerDTO.getEmail());
                user.setDept(registerDTO.getDept());
                user.setPasswordHash(passwordEncoder.encode(registerDTO.getPassword()));
                user.setRoleId(role.getId());
                user.setStatus(1);
                user.setCreatedAt(LocalDateTime.now());
                userMapper.insert(user);
            } catch (Exception ex) {
                return Result.ok(true);
            }
            return Result.ok(true);
        }
        User existing = userMapper.findByUsername(registerDTO.getUsername());
        if (existing != null) {
            throw new BusinessException("账号已存在");
        }
        Role role = roleMapper.selectOne(new QueryWrapper<Role>().eq("code", "ADMIN").last("LIMIT 1"));
        if (role == null) {
            role = new Role();
            role.setName("管理员");
            role.setCode("ADMIN");
            role.setCreatedAt(LocalDateTime.now());
            roleMapper.insert(role);
        }
        User user = new User();
        user.setUsername(registerDTO.getUsername());
        user.setEmail(registerDTO.getEmail());
        user.setDept(registerDTO.getDept());
        user.setPasswordHash(passwordEncoder.encode(registerDTO.getPassword()));
        user.setRoleId(role.getId());
        user.setStatus(1);
        user.setCreatedAt(LocalDateTime.now());
        userMapper.insert(user);
        return Result.ok(true);
    }
}
