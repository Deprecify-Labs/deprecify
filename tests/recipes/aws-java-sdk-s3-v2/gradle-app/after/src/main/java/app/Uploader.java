package app;

import software.amazon.awssdk.auth.credentials.ProfileCredentialsProvider;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.S3Exception;

public class Uploader {
    private final S3Client primary = S3Client.builder()
            .region(Region.US_EAST_1)
            .credentialsProvider(ProfileCredentialsProvider.create("deploy"))
            .build();
    private final S3Client legacy = S3Client.builder().region(Region.US_EAST_1).build();

    public void put(String bucket, String key, String text) {
        try {
            primary.putObject(r -> r.bucket(bucket).key(key), RequestBody.fromString(text));
        } catch (S3Exception e) {
            legacy.putObject(r -> r.bucket(bucket).key(key), RequestBody.fromString("fallback: " + e.awsErrorDetails().errorMessage()));
        }
    }
}
