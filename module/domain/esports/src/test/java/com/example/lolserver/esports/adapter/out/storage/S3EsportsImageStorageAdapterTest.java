package com.example.lolserver.esports.adapter.out.storage;

import com.example.lolserver.common.error.CoreException;
import com.example.lolserver.common.error.ErrorType;
import com.example.lolserver.esports.config.EsportsImageStorageProperties;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import software.amazon.awssdk.core.exception.SdkClientException;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.BDDMockito.given;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;

/**
 * 전용 버킷 계약. 키가 {@code esports/...} 로 시작해야 CloudFront 의 {@code /esports/*} behavior 가
 * 이 버킷으로 보내고, 공개 URL 경로가 키와 같아야 업로드한 이미지가 그대로 열린다.
 */
class S3EsportsImageStorageAdapterTest {

    private final S3Client s3Client = mock(S3Client.class);
    private final EsportsImageStorageProperties properties = new EsportsImageStorageProperties();
    private S3EsportsImageStorageAdapter adapter;

    @BeforeEach
    void setUp() {
        properties.setBucket("mmrtr-esports");
        properties.setKeyRoot("esports/dev");
        properties.setBaseUrl("https://static.metapick.me/");
        adapter = new S3EsportsImageStorageAdapter(s3Client, properties);
    }

    @DisplayName("전용 버킷에 {루트}/{yyyy}/{MM}/{uuid}.{확장자} 키로, 확정한 Content-Type 과 장기 캐시로 올린다")
    @Test
    void store_키와_헤더() {
        String url = adapter.store(new byte[] {1, 2, 3}, "image/png", "png");

        ArgumentCaptor<PutObjectRequest> request = ArgumentCaptor.forClass(PutObjectRequest.class);
        verify(s3Client).putObject(request.capture(), any(RequestBody.class));
        PutObjectRequest put = request.getValue();
        assertThat(put.bucket()).isEqualTo("mmrtr-esports");
        assertThat(put.key()).matches("esports/dev/\\d{4}/\\d{2}/[0-9a-f-]{36}\\.png");
        assertThat(put.contentType()).isEqualTo("image/png");
        assertThat(put.cacheControl()).contains("immutable");
        assertThat(url).isEqualTo("https://static.metapick.me/" + put.key());
    }

    @DisplayName("S3 가 실패하면 500(IMAGE_STORAGE_FAILED)")
    @Test
    void store_실패() {
        given(s3Client.putObject(any(PutObjectRequest.class), any(RequestBody.class)))
                .willThrow(SdkClientException.create("boom"));

        assertThatThrownBy(() -> adapter.store(new byte[] {1}, "image/png", "png"))
                .isInstanceOfSatisfying(CoreException.class,
                        e -> assertThat(e.getErrorType()).isEqualTo(ErrorType.IMAGE_STORAGE_FAILED));
    }
}
