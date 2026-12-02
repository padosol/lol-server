package com.example.lolserver.esports.config;

import lombok.Getter;
import lombok.Setter;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * e스포츠 이미지 전용 버킷 설정. 커뮤니티·게임 정적 자산 버킷(mmrtr-static)과 나눈다.
 *
 * <pre>
 *              local                          prod
 *   bucket     mmrtr-esports                  mmrtr-esports
 *   keyRoot    esports/dev                    esports/prod
 *   baseUrl    static.metapick.me             static.metapick.me
 * </pre>
 *
 * <p>버킷은 비공개이고 CloudFront {@code static.metapick.me} 의 {@code /esports/*} behavior 로만 읽힌다.
 * 그래서 키는 반드시 {@code esports/} 로 시작해야 한다. 운영 IAM(lol-server-s3)은
 * {@code mmrtr-esports/esports/prod/*} 에만 쓸 수 있다.
 *
 * <p>S3 클라이언트(리전)는 공유 커널의 {@code S3Config} 빈을 같이 쓴다 — 두 버킷 모두 ap-northeast-2 다.
 */
@Getter
@Setter
@Component
@ConfigurationProperties(prefix = "esports.image-storage")
public class EsportsImageStorageProperties {

    /** 값은 api-local.yml·api-prod.yml 이 준다. 설정이 빠지면 업로드가 실패할 뿐 다른 경로에 쓰지 않는다. */
    private String bucket;

    /** 환경을 가르는 키 prefix(esports/dev · esports/prod). */
    private String keyRoot;

    /** CloudFront 배포 주소. */
    private String baseUrl;
}
