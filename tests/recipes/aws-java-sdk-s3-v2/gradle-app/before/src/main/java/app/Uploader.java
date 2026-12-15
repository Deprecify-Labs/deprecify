package app;

import com.amazonaws.auth.profile.ProfileCredentialsProvider;
import com.amazonaws.regions.Regions;
import com.amazonaws.services.s3.AmazonS3;
import com.amazonaws.services.s3.AmazonS3Client;
import com.amazonaws.services.s3.AmazonS3ClientBuilder;
import com.amazonaws.services.s3.model.AmazonS3Exception;

public class Uploader {
    private final AmazonS3 primary = AmazonS3ClientBuilder.standard()
            .withRegion(Regions.US_EAST_1)
            .withCredentials(new ProfileCredentialsProvider("deploy"))
            .build();
    private final AmazonS3 legacy = new AmazonS3Client();

    public void put(String bucket, String key, String text) {
        try {
            primary.putObject(bucket, key, text);
        } catch (AmazonS3Exception e) {
            legacy.putObject(bucket, key, "fallback: " + e.getErrorMessage());
        }
    }
}
