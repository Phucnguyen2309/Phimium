package com.be.service.impl;

import com.be.config.MatchingProperties;
import com.be.dto.request.AiMatchRequest;
import com.be.exception.AppException;
import com.be.exception.ErrorCode;
import com.be.service.MatchingAiClient.SupportStatus;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.net.InetSocketAddress;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class GeminiMatchingClientTests {
    private static final UUID DEPARTURE = UUID.fromString("00000000-0000-0000-0000-000000000001");
    private static final UUID BUDDY = UUID.fromString("00000000-0000-0000-0000-000000000002");
    private final ObjectMapper mapper = new ObjectMapper();
    private final AtomicReference<JsonNode> request = new AtomicReference<>();
    private HttpServer server;
    private GeminiMatchingClient client;
    private ObjectNode result;

    @BeforeEach
    void startProvider() throws Exception {
        result = mapper.createObjectNode();
        result.putArray("choices").add(choice());
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/v1beta/models/gemini-3.1-flash-lite:generateContent", exchange -> {
            try {
                JsonNode body = mapper.readTree(exchange.getRequestBody());
                request.set(body);
                JsonNode schema = body.path("generationConfig").path("responseJsonSchema");
                // Reproduce the provider rejection for counted, nested array schemas.
                boolean tooComplex = !schema.findValues("maxItems").isEmpty()
                        || !schema.findValues("minItems").isEmpty();
                Object response = tooComplex
                        ? Map.of("error", Map.of("status", "INVALID_ARGUMENT", "message",
                                "The specified schema produces a constraint that has too many states for serving."))
                        : Map.of("candidates", List.of(Map.of("finishReason", "STOP", "content",
                                Map.of("parts", List.of(Map.of("text", mapper.writeValueAsString(result)))))));
                byte[] bytes = mapper.writeValueAsBytes(response);
                exchange.getResponseHeaders().set("Content-Type", "application/json");
                exchange.sendResponseHeaders(tooComplex ? 400 : 200, bytes.length);
                exchange.getResponseBody().write(bytes);
            } finally {
                exchange.close();
            }
        });
        server.start();
        MatchingProperties properties = new MatchingProperties();
        properties.getGemini().setApiKey("test-key");
        properties.getGemini().setModel("gemini-3.1-flash-lite");
        properties.getGemini().setBaseUrl("http://127.0.0.1:" + server.getAddress().getPort());
        client = new GeminiMatchingClient(properties, mapper);
    }

    @AfterEach
    void stopProvider() {
        if (server != null) server.stop(0);
    }

    @Test
    void ranksWithSimpleSchemaAndPreservesEvidence() {
        var choices = client.rank(new AiMatchRequest(), List.of(), 3);

        assertThat(choices).hasSize(1);
        assertThat(choices.get(0).departureId()).isEqualTo(DEPARTURE);
        assertThat(choices.get(0).buddyIds()).containsExactly(BUDDY);
        var evidence = choices.get(0).experienceEvidence().get(0);
        assertThat(evidence.requirementId()).isEqualTo("experience-1");
        assertThat(evidence.status()).isEqualTo(SupportStatus.SUPPORTED);
        assertThat(evidence.citations().get(0).factId()).isEqualTo("title");
        assertThat(evidence.citations().get(0).quote()).isEqualTo("A food tour");
        JsonNode schema = request.get().path("generationConfig").path("responseJsonSchema");
        assertThat(schema.findValues("maxLength")).isEmpty();
        assertThat(schema.findValues("minLength")).isEmpty();
        assertThat(schema.path("required")).contains(mapper.getNodeFactory().textNode("choices"));
        assertThat(schema.findValues("enum")).hasSize(1);
        assertThat(request.get().path("systemInstruction").path("parts").get(0).path("text").asText())
                .contains("Return at most 3 choices.");
    }

    @Test
    void acceptsNoMatches() {
        result.withArray("choices").removeAll();

        assertThat(client.rank(new AiMatchRequest(), List.of(), 3)).isEmpty();
    }

    @Test
    void acceptsMaximumResults() {
        result.withArray("choices").removeAll();
        for (int index = 0; index < 10; index++) {
            result.withArray("choices").add(choice().put("departureId", UUID.randomUUID().toString()));
        }

        assertThat(client.rank(new AiMatchRequest(), List.of(), 10)).hasSize(10);
    }

    @Test
    void acceptsMaximumEvidenceLimits() {
        ObjectNode choice = choice();
        ObjectNode evidence = (ObjectNode) choice.withArray("experienceEvidence").get(0);
        ObjectNode citation = (ObjectNode) evidence.withArray("citations").get(0);
        citation.put("quote", "x".repeat(800));
        evidence.withArray("citations").add(citation.deepCopy()).add(citation.deepCopy());
        for (int index = 2; index <= 12; index++) {
            choice.withArray("experienceEvidence").add(evidence.deepCopy().put("requirementId", "experience-" + index));
        }
        result.withArray("choices").removeAll();
        result.withArray("choices").add(choice);

        var choices = client.rank(new AiMatchRequest(), List.of(), 3);

        assertThat(choices).hasSize(1);
        assertThat(choices.get(0).experienceEvidence()).hasSize(12);
        assertThat(choices.get(0).experienceEvidence().get(0).citations()).hasSize(3);
        assertThat(choices.get(0).experienceEvidence().get(0).citations().get(0).quote()).hasSize(800);
    }

    @ParameterizedTest
    @ValueSource(strings = {"choices", "experienceEvidence", "citations", "longQuote", "emptyQuote",
            "blankQuote", "emptyFactId", "blankFactId", "emptyRequirementId", "blankRequirementId", "status"})
    void rejectsInvalidResultsLocally(String invalidField) {
        ObjectNode choice = (ObjectNode) result.withArray("choices").get(0);
        ObjectNode evidence = (ObjectNode) choice.withArray("experienceEvidence").get(0);
        ObjectNode citation = (ObjectNode) evidence.withArray("citations").get(0);
        switch (invalidField) {
            case "choices" -> result.withArray("choices").add(choice.deepCopy()).add(choice.deepCopy()).add(choice.deepCopy());
            case "experienceEvidence" -> {
                for (int index = 0; index < 12; index++) choice.withArray("experienceEvidence").add(evidence.deepCopy());
            }
            case "citations" -> evidence.withArray("citations").add(citation.deepCopy())
                    .add(citation.deepCopy()).add(citation.deepCopy());
            case "longQuote" -> citation.put("quote", "x".repeat(801));
            case "emptyQuote" -> citation.put("quote", "");
            case "blankQuote" -> citation.put("quote", " \t\n");
            case "emptyFactId" -> citation.put("factId", "");
            case "blankFactId" -> citation.put("factId", " ");
            case "emptyRequirementId" -> evidence.put("requirementId", "");
            case "blankRequirementId" -> evidence.put("requirementId", " ");
            case "status" -> evidence.put("status", "UNKNOWN");
            default -> throw new IllegalArgumentException(invalidField);
        }

        assertThatThrownBy(() -> client.rank(new AiMatchRequest(), List.of(), 3))
                .isInstanceOfSatisfying(AppException.class,
                        exception -> assertThat(exception.getErrorCode()).isEqualTo(ErrorCode.AI_INVALID_RESPONSE));
    }

    @ParameterizedTest
    @ValueSource(strings = {"NOT_SUPPORTED", "INSUFFICIENT_INFORMATION"})
    void parsesUnsupportedAssessmentsWithoutCitations(String status) {
        ObjectNode evidence = (ObjectNode) result.withArray("choices").get(0).path("experienceEvidence").get(0);
        evidence.put("status", status);
        evidence.withArray("citations").removeAll();

        var choices = client.rank(new AiMatchRequest(), List.of(), 3);

        assertThat(choices.get(0).experienceEvidence().get(0).status()).isEqualTo(SupportStatus.valueOf(status));
        assertThat(choices.get(0).experienceEvidence().get(0).citations()).isEmpty();
    }

    private ObjectNode choice() {
        ObjectNode choice = mapper.createObjectNode().put("departureId", DEPARTURE.toString());
        choice.putArray("buddyIds").add(BUDDY.toString());
        ObjectNode evidence = choice.putArray("experienceEvidence").addObject()
                .put("requirementId", "experience-1").put("status", "SUPPORTED");
        evidence.putArray("citations").addObject().put("factId", "title").put("quote", "A food tour");
        return choice;
    }
}
