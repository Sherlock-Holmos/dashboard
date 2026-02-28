package com.audit.cockpit.service.impl;

import java.util.List;

import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.beans.factory.annotation.Value;

import com.audit.cockpit.dto.request.LoginDTO;
import com.audit.cockpit.dto.response.LoginResponse;
import com.audit.cockpit.dto.response.UserInfoResponse;
import com.audit.cockpit.entity.Permission;
import com.audit.cockpit.entity.Role;
import com.audit.cockpit.entity.User;
import com.audit.cockpit.exception.BusinessException;
import com.audit.cockpit.mapper.PermissionMapper;
import com.audit.cockpit.mapper.RoleMapper;
import com.audit.cockpit.mapper.UserMapper;
import com.audit.cockpit.service.AuthService;
import com.audit.cockpit.utils.JwtUtil;

@Service
public class AuthServiceImpl implements AuthService {
    private final UserMapper userMapper;
    private final RoleMapper roleMapper;
    private final PermissionMapper permissionMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;
    @Value("${security.open:false}")
    private boolean securityOpen;

    public AuthServiceImpl(
        UserMapper userMapper,
        RoleMapper roleMapper,
        PermissionMapper permissionMapper,
        PasswordEncoder passwordEncoder,
        JwtUtil jwtUtil
    ) {
        this.userMapper = userMapper;
        this.roleMapper = roleMapper;
        this.permissionMapper = permissionMapper;
        this.passwordEncoder = passwordEncoder;
        this.jwtUtil = jwtUtil;
    }

    @Override
    public LoginResponse login(LoginDTO loginDTO) {
        User user = userMapper.findByUsername(loginDTO.getUsername());
        if (user == null) {
            if (securityOpen) {
                String token = jwtUtil.generateToken(loginDTO.getUsername());
                return new LoginResponse(token);
            }
            throw new BusinessException("Invalid credentials");
        }
        if (user.getStatus() != null && user.getStatus() == 0) {
            throw new BusinessException("Invalid credentials");
        }
        if (!passwordEncoder.matches(loginDTO.getPassword(), user.getPasswordHash())) {
            if (securityOpen) {
                String token = jwtUtil.generateToken(user.getUsername());
                return new LoginResponse(token);
            }
            throw new BusinessException("Invalid credentials");
        }
        String token = jwtUtil.generateToken(user.getUsername());
        return new LoginResponse(token);
    }

    @Override
    public UserInfoResponse currentUser(String username) {
        User user = userMapper.findByUsername(username);
        Role role = null;
        List<Permission> permissions = List.of();
        if (user != null) {
            role = roleMapper.selectById(user.getRoleId());
            permissions = permissionMapper.findByRoleId(user.getRoleId());
        } else if (!securityOpen) {
            throw new BusinessException("User not found");
        }
        List<String> permissionCodes = permissions.stream().map(Permission::getCode).toList();
        if (permissionCodes.isEmpty()) {
            permissionCodes = List.of(
                "dashboard:view",
                "dashboard:manage",
                "data:manage",
                "data:fusion",
                "data:model",
                "rectification:manage",
                "report:manage",
                "integration:manage",
                "warning:manage",
                "system:manage",
                "system:access",
                "system:parameters",
                "system:users",
                "system:roles",
                "system:permissions",
                "system:logs",
                "system:updates",
                "system:announcements"
            );
        }
        String roleCode = role != null ? role.getCode() : "USER";
        String mappedRole = switch (roleCode.toUpperCase()) {
            case "ADMIN" -> "admin";
            case "ANALYST" -> "analyst";
            case "OPERATOR" -> "operator";
            case "VIEWER" -> "viewer";
            default -> "viewer";
        };
        UserInfoResponse response = new UserInfoResponse();
        if (user != null) {
            response.setId(user.getId());
            response.setName(user.getUsername());
            response.setUsername(user.getUsername());
        } else {
            response.setId(0L);
            response.setName(username);
            response.setUsername(username);
        }
        response.setRole(mappedRole);
        response.setPermissions(permissionCodes);
        return response;
    }
}
