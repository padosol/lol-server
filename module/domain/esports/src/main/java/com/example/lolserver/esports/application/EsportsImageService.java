package com.example.lolserver.esports.application;

import com.example.lolserver.common.error.CoreException;
import com.example.lolserver.common.error.ErrorType;
import com.example.lolserver.esports.application.port.in.EsportsImageUseCase;
import com.example.lolserver.esports.application.port.out.EsportsImageStoragePort;
import com.example.lolserver.esports.domain.vo.EsportsImageType;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

/**
 * 로고·인물 사진 업로드. 관리자만 쓰고 원본을 그대로 저장한다 — 투명 배경 PNG 로고를 재인코딩하지 않는다.
 *
 * <p>업로드한 뒤 폼을 저장하지 않으면 버킷에 쓰이지 않는 객체가 남는다. 관리자 업로드라 양이 적어
 * 지금은 정리하지 않는다.
 */
@Service
@RequiredArgsConstructor
public class EsportsImageService implements EsportsImageUseCase {

    /** 로고·사진에 충분한 크기. Spring multipart 한도(5MB)보다 작게 둬 이 문구로 거절된다. */
    static final int MAX_BYTES = 2 * 1024 * 1024;

    private final EsportsImageStoragePort esportsImageStoragePort;

    @Override
    public String upload(byte[] content) {
        if (content == null || content.length == 0) {
            throw new CoreException(ErrorType.IMAGE_FILE_REQUIRED);
        }
        if (content.length > MAX_BYTES) {
            throw new CoreException(ErrorType.IMAGE_SIZE_EXCEEDED);
        }
        EsportsImageType type = EsportsImageType.detect(content)
                .orElseThrow(() -> new CoreException(ErrorType.IMAGE_TYPE_NOT_SUPPORTED));
        return esportsImageStoragePort.store(content, type.contentType(), type.extension());
    }
}
