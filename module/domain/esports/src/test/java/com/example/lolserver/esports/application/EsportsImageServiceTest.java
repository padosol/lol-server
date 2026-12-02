package com.example.lolserver.esports.application;

import com.example.lolserver.common.error.CoreException;
import com.example.lolserver.common.error.ErrorType;
import com.example.lolserver.esports.application.port.out.EsportsImageStoragePort;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class EsportsImageServiceTest {

    private static final byte[] PNG = {(byte) 0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A, 0, 0, 0, 0x0D};

    private final List<String> stored = new ArrayList<>();
    private final EsportsImageStoragePort storage = (content, contentType, extension) -> {
        stored.add(contentType + " " + extension + " " + content.length);
        return "https://static.metapick.me/esports/dev/2026/11/x." + extension;
    };
    private final EsportsImageService service = new EsportsImageService(storage);

    @DisplayName("PNG 는 실제 형식의 Content-Type·확장자로 저장하고 공개 URL 을 돌려준다")
    @Test
    void upload_png() {
        String url = service.upload(PNG);

        assertThat(url).isEqualTo("https://static.metapick.me/esports/dev/2026/11/x.png");
        assertThat(stored).containsExactly("image/png png " + PNG.length);
    }

    @DisplayName("빈 파일은 400(IMAGE_FILE_REQUIRED)")
    @Test
    void upload_빈파일() {
        assertThatThrownBy(() -> service.upload(new byte[0]))
                .isInstanceOfSatisfying(CoreException.class,
                        e -> assertThat(e.getErrorType()).isEqualTo(ErrorType.IMAGE_FILE_REQUIRED));
        assertThat(stored).isEmpty();
    }

    @DisplayName("PNG·JPEG·WebP 가 아니면 400(IMAGE_TYPE_NOT_SUPPORTED) — 저장하지 않는다")
    @Test
    void upload_허용하지않는형식() {
        assertThatThrownBy(() -> service.upload("<svg/>".getBytes()))
                .isInstanceOfSatisfying(CoreException.class,
                        e -> assertThat(e.getErrorType()).isEqualTo(ErrorType.IMAGE_TYPE_NOT_SUPPORTED));
        assertThat(stored).isEmpty();
    }

    @DisplayName("2MB 를 넘으면 400(IMAGE_SIZE_EXCEEDED)")
    @Test
    void upload_용량초과() {
        byte[] big = Arrays.copyOf(PNG, EsportsImageService.MAX_BYTES + 1);

        assertThatThrownBy(() -> service.upload(big))
                .isInstanceOfSatisfying(CoreException.class,
                        e -> assertThat(e.getErrorType()).isEqualTo(ErrorType.IMAGE_SIZE_EXCEEDED));
        assertThat(stored).isEmpty();
    }
}
