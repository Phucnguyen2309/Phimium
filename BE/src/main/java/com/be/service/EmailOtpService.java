package com.be.service;

import com.be.dto.request.RegisterRequest;

public interface EmailOtpService {
 void sendRegistrationOtp(RegisterRequest request);

 void verifyOtp(String email,String otp);

 void resendOtp(String email);
}
