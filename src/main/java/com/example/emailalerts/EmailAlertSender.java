package com.example.emailalerts;

import jakarta.mail.Message;
import jakarta.mail.MessagingException;
import jakarta.mail.PasswordAuthentication;
import jakarta.mail.Session;
import jakarta.mail.Transport;
import jakarta.mail.internet.InternetAddress;
import jakarta.mail.internet.MimeMessage;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;

public class EmailAlertSender {
    private static final String SELECT_PENDING_EMAILS = """
            SELECT TOP (?) id, recipient, subject, body
            FROM email_queue
            WHERE status = 'PENDING'
            ORDER BY created_at ASC
            """;

    private static final String MARK_SENT = """
            UPDATE email_queue
            SET status = 'SENT', sent_at = CURRENT_TIMESTAMP, last_error = NULL
            WHERE id = ?
            """;

    private static final String MARK_FAILED = """
            UPDATE email_queue
            SET attempts = attempts + 1,
                last_error = ?,
                status = CASE WHEN attempts + 1 >= ? THEN 'FAILED' ELSE 'PENDING' END
            WHERE id = ?
            """;

    public static void main(String[] args) {
        AppConfig config = AppConfig.fromEnvironment();

        System.out.printf("[%s] Reading pending email alerts...%n", Instant.now());

        try (Connection connection = DriverManager.getConnection(
                config.dbUrl(),
                config.dbUser(),
                config.dbPassword()
        )) {
            EmailAlertSender sender = new EmailAlertSender(config, connection);
            int sentCount = sender.sendPendingEmails();
            System.out.printf("Done. Sent %d email(s).%n", sentCount);
        } catch (SQLException exception) {
            System.err.println("Database error: " + exception.getMessage());
            System.exit(1);
        }
    }

    private final AppConfig config;
    private final Connection connection;
    private final Session mailSession;

    public EmailAlertSender(AppConfig config, Connection connection) {
        this.config = config;
        this.connection = connection;
        this.mailSession = createMailSession(config);
    }

    public int sendPendingEmails() throws SQLException {
        List<EmailAlert> alerts = fetchPendingEmails();
        int sentCount = 0;

        for (EmailAlert alert : alerts) {
            try {
                sendEmail(alert);
                markSent(alert.id());
                sentCount++;
                System.out.printf("Sent alert %d to %s%n", alert.id(), alert.recipient());
            } catch (MessagingException exception) {
                markFailed(alert.id(), exception.getMessage());
                System.err.printf("Failed alert %d: %s%n", alert.id(), exception.getMessage());
            }
        }

        return sentCount;
    }

    private List<EmailAlert> fetchPendingEmails() throws SQLException {
        List<EmailAlert> alerts = new ArrayList<>();

        try (PreparedStatement statement = connection.prepareStatement(SELECT_PENDING_EMAILS)) {
            statement.setInt(1, config.batchSize());

            try (ResultSet resultSet = statement.executeQuery()) {
                while (resultSet.next()) {
                    alerts.add(new EmailAlert(
                            resultSet.getLong("id"),
                            resultSet.getString("recipient"),
                            resultSet.getString("subject"),
                            resultSet.getString("body")
                    ));
                }
            }
        }

        return alerts;
    }

    private void sendEmail(EmailAlert alert) throws MessagingException {
        Message message = new MimeMessage(mailSession);
        message.setFrom(new InternetAddress(config.smtpFrom()));
        message.setRecipients(Message.RecipientType.TO, InternetAddress.parse(alert.recipient()));
        message.setSubject(alert.subject());
        message.setText(alert.body());

        Transport.send(message);
    }

    private void markSent(long id) throws SQLException {
        try (PreparedStatement statement = connection.prepareStatement(MARK_SENT)) {
            statement.setLong(1, id);
            statement.executeUpdate();
        }
    }

    private void markFailed(long id, String errorMessage) throws SQLException {
        try (PreparedStatement statement = connection.prepareStatement(MARK_FAILED)) {
            statement.setString(1, trimForDatabase(errorMessage));
            statement.setInt(2, config.maxAttempts());
            statement.setLong(3, id);
            statement.executeUpdate();
        }
    }

    private static Session createMailSession(AppConfig config) {
        Properties properties = new Properties();
        properties.put("mail.smtp.auth", "true");
        properties.put("mail.smtp.starttls.enable", String.valueOf(config.smtpStartTls()));
        properties.put("mail.smtp.host", config.smtpHost());
        properties.put("mail.smtp.port", String.valueOf(config.smtpPort()));

        return Session.getInstance(properties, new jakarta.mail.Authenticator() {
            @Override
            protected PasswordAuthentication getPasswordAuthentication() {
                return new PasswordAuthentication(config.smtpUser(), config.smtpPassword());
            }
        });
    }

    private static String trimForDatabase(String value) {
        if (value == null) {
            return null;
        }
        return value.length() > 1000 ? value.substring(0, 1000) : value;
    }

    private record EmailAlert(long id, String recipient, String subject, String body) {
    }
}
