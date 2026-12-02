package com.example.lolserver.esports.application.port.out;

/**
 * e스포츠 이미지 저장소(전용 버킷). 바이트만 주고받아 애플리케이션 계층에 S3 타입이 들어오지 않는다.
 */
public interface EsportsImageStoragePort {

    /** 새 키로 저장하고 공개 URL 을 돌려준다. contentType·extension 은 서버가 판별한 값이다. */
    String store(byte[] content, String contentType, String extension);
}
