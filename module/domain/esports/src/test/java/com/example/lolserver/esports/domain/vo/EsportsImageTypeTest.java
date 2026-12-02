package com.example.lolserver.esports.domain.vo;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;

import static org.assertj.core.api.Assertions.assertThat;

class EsportsImageTypeTest {

    static final byte[] PNG = {(byte) 0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A, 0, 0, 0, 0x0D};
    static final byte[] JPEG = {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF, (byte) 0xE0, 0, 0x10};
    static final byte[] WEBP = "RIFF\u0000\u0000\u0000\u0000WEBPVP8 ".getBytes(StandardCharsets.ISO_8859_1);

    @DisplayName("PNG·JPEG·WebP 는 매직바이트로 판별한다")
    @Test
    void detect_허용형식() {
        assertThat(EsportsImageType.detect(PNG)).contains(EsportsImageType.PNG);
        assertThat(EsportsImageType.detect(JPEG)).contains(EsportsImageType.JPEG);
        assertThat(EsportsImageType.detect(WEBP)).contains(EsportsImageType.WEBP);
        assertThat(EsportsImageType.PNG.contentType()).isEqualTo("image/png");
        assertThat(EsportsImageType.JPEG.extension()).isEqualTo("jpg");
    }

    @DisplayName("SVG·GIF·짧은 바이트는 판별하지 않는다 — SVG 는 스크립트를 품을 수 있다")
    @Test
    void detect_거부형식() {
        assertThat(EsportsImageType.detect("<svg xmlns=\"http://www.w3.org/2000/svg\"/>".getBytes())).isEmpty();
        assertThat(EsportsImageType.detect("GIF89a....".getBytes())).isEmpty();
        assertThat(EsportsImageType.detect("RIFF0000WAVE".getBytes())).isEmpty();
        assertThat(EsportsImageType.detect(new byte[] {(byte) 0x89, 'P'})).isEmpty();
        assertThat(EsportsImageType.detect(new byte[0])).isEmpty();
    }
}
