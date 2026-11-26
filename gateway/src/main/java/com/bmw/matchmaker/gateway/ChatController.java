package com.bmw.matchmaker.gateway;

import org.springframework.web.bind.annotation.*;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.File;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "*")
public class ChatController {

    @PostMapping("/chat")
    public String chat(@RequestBody Map<String, String> payload) {
        String sessionId = payload.get("sessionId");
        String message = payload.get("message");
        if (sessionId == null || sessionId.isEmpty()) {
            return "{\"error\": \"sessionId is required\"}";
        }
        if (message == null) {
            message = "";
        }

        try {
            // Workspace path config
            String workspaceDir = "c:\\Users\\AlamA\\OneDrive\\Desktop\\challenges";
            String agentScript = workspaceDir + "\\agent.py";

            List<String> command = new ArrayList<>();
            command.add("py");
            command.add(agentScript);
            command.add("--session_id");
            command.add(sessionId);
            command.add("--message");
            command.add(message);

            ProcessBuilder pb = new ProcessBuilder(command);
            pb.directory(new File(workspaceDir));
            
            // Forward Anthropic API key if present in parent environment
            Map<String, String> env = pb.environment();
            String anthropicKey = System.getenv("ANTHROPIC_API_KEY");
            if (anthropicKey != null) {
                env.put("ANTHROPIC_API_KEY", anthropicKey);
            }

            Process process = pb.start();

            // Read stdout
            StringBuilder output = new StringBuilder();
            try (BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    output.append(line).append("\n");
                }
            }

            // Read stderr
            StringBuilder errors = new StringBuilder();
            try (BufferedReader errorReader = new BufferedReader(new InputStreamReader(process.getErrorStream()))) {
                String line;
                while ((line = errorReader.readLine()) != null) {
                    errors.append(line).append("\n");
                }
            }

            int exitCode = process.waitFor();
            if (exitCode != 0) {
                System.err.println("Python script exited with error code " + exitCode);
                System.err.println("Error output:\n" + errors.toString());
                // Return structured JSON error
                String cleanErrors = errors.toString().replace("\"", "\\\"").replace("\n", " ").replace("\r", "");
                return "{\"error\": \"Python agent error\", \"details\": \"" + cleanErrors + "\"}";
            }

            return output.toString();
        } catch (Exception e) {
            e.printStackTrace();
            String cleanMessage = e.getMessage() != null ? e.getMessage().replace("\"", "\\\"") : "Unknown gateway exception";
            return "{\"error\": \"Gateway exception\", \"details\": \"" + cleanMessage + "\"}";
        }
    }
}
