package com.example.lolserver.esports.adapter.out.storage;

import com.example.lolserver.common.error.CoreException;
import com.example.lolserver.common.error.ErrorType;
import com.example.lolserver.esports.application.port.out.EsportsImageStoragePort;
import com.example.lolserver.esports.config.EsportsImageStorageProperties;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;
import software.amazon.awssdk.core.exception.SdkException;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;

import java.time.LocalDate;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.UUID;

/**
 * 전용 버킷(mmrtr-esports)에 올린다. 키는 {@code {keyRoot}/{yyyy}/{MM}/{uuid}.{ext}} 이고 공개 URL 경로가
 * 키와 같다 — CloudFront 가 {@code /esports/*} 를 이 버킷으로 그대로 넘긴다.
 *
 * <p>원본 파일명을 쓰지 않는다(경로 조작·인코딩·정보 노출). 키가 UUID 라 내용이 바뀌지 않으므로
 * 캐시를 최대로 잡는다 — 로고를 바꾸면 새 URL 이 된다.
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class S3EsportsImageStorageAdapter implements EsportsImageStoragePort {

    private static final DateTimeFormatter KEY_DATE = DateTimeFormatter.ofPattern("yyyy/MM");
    private static final String CACHE_CONTROL = "public, max-age=31536000, immutable";

    private final S3Client s3Client;
    private final EsportsImageStorageProperties properties;

    @Override
    public String store(byte[] content, String contentType, String extension) {
        String key = "%s/%s/%s.%s".formatted(
                properties.getKeyRoot(),
                LocalDate.now(ZoneId.systemDefault()).format(KEY_DATE),
                UUID.randomUUID(),
                extension);
        try {
            s3Client.putObject(
                    PutObjectRequest.builder()
                            .bucket(properties.getBucket())
                            .key(key)
                            // 서버가 판별한 값으로 고정한다 — 클라이언트 헤더를 흘리면 MIME 스니핑과 맞물린다.
                            .contentType(contentType)
                            .contentDisposition("inline")
                            .cacheControl(CACHE_CONTROL)
                            .build(),
                    RequestBody.fromBytes(content));
        } catch (SdkException e) {
            log.error("e스포츠 이미지 업로드 실패: bucket={}, key={}", properties.getBucket(), key, e);
            throw new CoreException(ErrorType.IMAGE_STORAGE_FAILED);
        }
        return toUrl(key);
    }

    private String toUrl(String key) {
        String baseUrl = properties.getBaseUrl();
        String normalized = baseUrl.endsWith("/") ? baseUrl.substring(0, baseUrl.length() - 1) : baseUrl;
        return normalized + "/" + key;
    }
}
