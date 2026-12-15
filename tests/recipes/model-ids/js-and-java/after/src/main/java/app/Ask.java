package app;

import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.chat.completions.ChatCompletionCreateParams;

public class Ask {
    static final String DEFAULT_MODEL = "gpt-6-luna";

    public static String ask(String question) {
        OpenAIClient client = OpenAIOkHttpClient.fromEnv();
        ChatCompletionCreateParams params = ChatCompletionCreateParams.builder()
                .model("gpt-6-luna")
                .addUserMessage(question)
                .build();
        return client.chat().completions().create(params).choices().get(0).message().content().orElse("");
    }
}
