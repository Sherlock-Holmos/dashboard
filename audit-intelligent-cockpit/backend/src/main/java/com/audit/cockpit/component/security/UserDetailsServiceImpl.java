package com.audit.cockpit.component.security;

import java.util.Collections;

import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

import com.audit.cockpit.entity.Role;
import com.audit.cockpit.entity.User;
import com.audit.cockpit.mapper.RoleMapper;
import com.audit.cockpit.mapper.UserMapper;

@Service
public class UserDetailsServiceImpl implements UserDetailsService {
	private final UserMapper userMapper;
	private final RoleMapper roleMapper;

	public UserDetailsServiceImpl(UserMapper userMapper, RoleMapper roleMapper) {
		this.userMapper = userMapper;
		this.roleMapper = roleMapper;
	}

	@Override
	public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
		User user = userMapper.findByUsername(username);
		if (user == null) {
			throw new UsernameNotFoundException("User not found");
		}
		Role role = roleMapper.selectById(user.getRoleId());
		String roleCode = role != null ? role.getCode() : "USER";
		return new org.springframework.security.core.userdetails.User(
			user.getUsername(),
			user.getPasswordHash(),
			Collections.singletonList(new SimpleGrantedAuthority("ROLE_" + roleCode))
		);
	}
}
