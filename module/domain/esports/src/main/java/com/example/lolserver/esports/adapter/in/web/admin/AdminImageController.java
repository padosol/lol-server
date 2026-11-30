package com.example.lolserver.esports.adapter.in.web.admin;

import com.example.lolserver.common.error.CoreException;
import com.example.lolserver.common.error.ErrorType;
import com.example.lolserver.common.web.response.ApiResponse;
import com.example.lolserver.esports.adapter.in.web.admin.response.ImageUploadResponse;
import com.example.lolserver.esports.application.port.in.EsportsImageUseCase;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

/**
 * 관리자 — 리그·팀 로고와 인물 사진 업로드(서버 경유 멀티파트). 형식을 버킷에 올리기 전에 서버가 확인한다.
 * {@code /api/v1/admin/**} 는 ADMIN 만 (SecurityConfig).
 */
@RestController
@RequestMapping("/api/v1/admin/esports")
@RequiredArgsConstructor
public class AdminImageController {

    private final EsportsImageUseCase esportsImageUseCase;

    @PostMapping(value = "/images", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<ApiResponse<ImageUploadResponse>> uploadImage(@RequestPart("file") MultipartFile file) {
        String url = esportsImageUseCase.upload(readBytes(file));
        return ResponseEntity.status(HttpStatus.CREATED).body(ApiResponse.success(new ImageUploadResponse(url)));
    }

    private byte[] readBytes(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new CoreException(ErrorType.IMAGE_FILE_REQUIRED);
        }
        try {
            return file.getBytes();
        } catch (IOException e) {
            throw new CoreException(ErrorType.IMAGE_INVALID);
        }
    }
}
