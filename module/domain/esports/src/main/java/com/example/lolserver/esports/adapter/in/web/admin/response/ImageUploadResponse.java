package com.example.lolserver.esports.adapter.in.web.admin.response;

/** 업로드한 이미지의 공개 URL. 등록·수정 요청의 imageUrl·darkImageUrl 에 그대로 넣는다. */
public record ImageUploadResponse(String url) {
}
