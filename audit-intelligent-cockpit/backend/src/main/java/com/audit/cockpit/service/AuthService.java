package com.audit.cockpit.service;

import com.audit.cockpit.dto.request.LoginDTO;
import com.audit.cockpit.dto.response.LoginResponse;
import com.audit.cockpit.dto.response.UserInfoResponse;

public interface AuthService {
    LoginResponse login(LoginDTO loginDTO);

    UserInfoResponse currentUser(String username);
}
