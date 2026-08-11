package com.example.emailalerts;

public record AppConfig(
        String dbUrl,
        String dbUser,
        String dbPassword,
        String smtpHost,
        int smtpPort,
        String smtpUser,
        String smtpPassword,
        String smtpFrom,
        boolean smtpStartTls,
        int batchSize,
        int maxAttempts
) {
    public static AppConfig fromEnvironment() {
        return new AppConfig(
                required("DB_URL"),
                required("DB_USER"),
                required("DB_PASSWORD"),
                required("SMTP_HOST"),
                integer("SMTP_PORT", 587),
                required("SMTP_USER"),
                required("SMTP_PASSWORD"),
                optional("SMTP_FROM", required("SMTP_USER")),
                bool("SMTP_STARTTLS", true),
                integer("BATCH_SIZE", 25),
                integer("MAX_ATTEMPTS", 3)
        );
    }

    private static String required(String name) {
        String value = System.getenv(name);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException("Missing required environment variable: " + name);
        }
        return value;
    }

    private static String optional(String name, String defaultValue) {
        String value = System.getenv(name);
        return value == null || value.isBlank() ? defaultValue : value;
    }

    private static int integer(String name, int defaultValue) {
        String value = System.getenv(name);
        if (value == null || value.isBlank()) {
            return defaultValue;
        }
        return Integer.parseInt(value);
    }

    private static boolean bool(String name, boolean defaultValue) {
        String value = System.getenv(name);
        if (value == null || value.isBlank()) {
            return defaultValue;
        }
        return Boolean.parseBoolean(value);
    }
}
