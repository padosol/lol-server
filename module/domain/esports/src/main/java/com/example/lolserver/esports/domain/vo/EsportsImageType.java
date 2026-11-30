package com.example.lolserver.esports.domain.vo;

import java.util.Optional;

/**
 * e스포츠 이미지(리그·팀 로고, 인물 사진)로 받는 형식. 클라이언트가 보낸 Content-Type 이 아니라
 * 파일 앞부분의 매직바이트로 판별한다.
 *
 * <p>SVG 는 일부러 없다 — 스크립트를 품을 수 있어 CDN 에서 직접 열면 저장형 XSS 가 된다.
 * GIF 도 받지 않는다 — 로고·사진에 쓸 일이 없다.
 */
public enum EsportsImageType {
    PNG("image/png", "png"),
    JPEG("image/jpeg", "jpg"),
    WEBP("image/webp", "webp");

    private static final byte[] PNG_SIGNATURE = {(byte) 0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A};
    private static final byte[] JPEG_SIGNATURE = {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF};
    private static final byte[] RIFF = {'R', 'I', 'F', 'F'};
    private static final byte[] WEBP_MARK = {'W', 'E', 'B', 'P'};
    private static final int WEBP_MARK_OFFSET = 8;

    private final String contentType;
    private final String extension;

    EsportsImageType(String contentType, String extension) {
        this.contentType = contentType;
        this.extension = extension;
    }

    public String contentType() {
        return contentType;
    }

    public String extension() {
        return extension;
    }

    public static Optional<EsportsImageType> detect(byte[] content) {
        if (content == null) {
            return Optional.empty();
        }
        if (startsWith(content, 0, PNG_SIGNATURE)) {
            return Optional.of(PNG);
        }
        if (startsWith(content, 0, JPEG_SIGNATURE)) {
            return Optional.of(JPEG);
        }
        if (startsWith(content, 0, RIFF) && startsWith(content, WEBP_MARK_OFFSET, WEBP_MARK)) {
            return Optional.of(WEBP);
        }
        return Optional.empty();
    }

    private static boolean startsWith(byte[] content, int offset, byte[] signature) {
        if (content.length < offset + signature.length) {
            return false;
        }
        for (int i = 0; i < signature.length; i++) {
            if (content[offset + i] != signature[i]) {
                return false;
            }
        }
        return true;
    }
}
