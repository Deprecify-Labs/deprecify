package app;

import java.net.URI;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.awscore.exception.AwsServiceException;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.Bucket;
import software.amazon.awssdk.services.s3.model.S3Object;
import java.io.File;
import java.util.ArrayList;
import java.util.List;

/** Keeps documents in S3. */
public class Store {
    private final S3Client s3;

    public Store(String endpoint, String region) {
        s3 = S3Client.builder()
                .endpointOverride(URI.create(endpoint)).region(Region.of(region))
                .forcePathStyle(true)
                .credentialsProvider(StaticCredentialsProvider.create(AwsBasicCredentials.create("id", "secret")))
                .build();
    }

    public void save(String bucket, String key, String body) {
        s3.putObject(r -> r.bucket(bucket).key(key), RequestBody.fromString(body));
    }

    public void upload(String bucket, String key, File file) {
        s3.putObject(r -> r.bucket(bucket).key(key), RequestBody.fromFile(file));
    }

    public String load(String bucket, String key) {
        try {
            return s3.getObjectAsBytes(r -> r.bucket(bucket).key(key)).asUtf8String();
        } catch (AwsServiceException e) {
            System.err.println(e.statusCode() + " " + e.awsErrorDetails().errorCode());
            throw e;
        }
    }

    public List<String> keys(String bucket) {
        List<String> out = new ArrayList<>();
        for (S3Object summary : s3.listObjectsV2(r -> r.bucket(bucket)).contents()) {
            out.add(summary.key() + ":" + summary.size());
        }
        return out;
    }

    public List<String> buckets() {
        List<String> names = new ArrayList<>();
        for (Bucket bucket : s3.listBuckets().buckets()) {
            names.add(bucket.name());
        }
        return names;
    }

    public void reset(String bucket, String key) {
        s3.deleteObject(r -> r.bucket(bucket).key(key));
        s3.copyObject(r -> r.sourceBucket(bucket).sourceKey(key + ".bak").destinationBucket(bucket).destinationKey(key));
        s3.deleteBucket(r -> r.bucket(bucket + "-old"));
        s3.createBucket(r -> r.bucket(bucket + "-new"));
    }
}
