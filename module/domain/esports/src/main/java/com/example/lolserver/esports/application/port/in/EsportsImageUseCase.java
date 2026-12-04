package com.example.lolserver.esports.application.port.in;

/** 관리자 — 리그·팀 로고와 인물 사진 업로드. 돌려준 공개 URL 을 각 등록·수정 요청의 이미지 필드에 넣는다. */
public interface EsportsImageUseCase {

    /** 형식(PNG·JPEG·WebP)과 용량을 검사한 뒤 전용 버킷에 올리고 공개 URL 을 돌려준다. */
    String upload(byte[] content);
}
