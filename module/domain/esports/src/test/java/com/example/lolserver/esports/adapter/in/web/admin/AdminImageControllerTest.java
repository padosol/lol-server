package com.example.lolserver.esports.adapter.in.web.admin;

import com.example.lolserver.common.test.RestDocsSupport;
import com.example.lolserver.common.web.CoreExceptionAdvice;
import com.example.lolserver.esports.application.port.in.EsportsImageUseCase;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import static com.example.lolserver.esports.adapter.in.web.EsportsDocs.doc;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.BDDMockito.given;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.springframework.restdocs.mockmvc.RestDocumentationRequestBuilders.multipart;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@DisplayName("AdminImageController 테스트")
@ExtendWith(MockitoExtension.class)
class AdminImageControllerTest extends RestDocsSupport {

    @Mock
    private EsportsImageUseCase esportsImageUseCase;

    @Override
    protected Object initController() {
        return new AdminImageController(esportsImageUseCase);
    }

    @DisplayName("이미지 업로드 API — 공개 URL 을 돌려준다")
    @Test
    void uploadImage_201() throws Exception {
        byte[] bytes = {(byte) 0x89, 'P', 'N', 'G'};
        given(esportsImageUseCase.upload(any())).willReturn("https://static.metapick.me/esports/prod/2026/11/a.png");

        mockMvc.perform(multipart("/api/v1/admin/esports/images")
                        .file(new MockMultipartFile("file", "t1.png", "image/png", bytes)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.data.url").value("https://static.metapick.me/esports/prod/2026/11/a.png"))
                .andDo(doc("admin-esports-image-upload"));

        verify(esportsImageUseCase).upload(bytes);
    }

    @DisplayName("빈 파일이면 400 — 업로드하지 않는다")
    @Test
    void uploadImage_빈파일은_400() throws Exception {
        MockMvc withAdvice = MockMvcBuilders.standaloneSetup(initController())
                .setControllerAdvice(new CoreExceptionAdvice())
                .build();

        withAdvice.perform(multipart("/api/v1/admin/esports/images")
                        .file(new MockMultipartFile("file", "empty.png", "image/png", new byte[0])))
                .andExpect(status().isBadRequest());

        verifyNoInteractions(esportsImageUseCase);
    }
}
