package app;

import com.amazonaws.AmazonServiceException;
import com.amazonaws.auth.AWSStaticCredentialsProvider;
import com.amazonaws.auth.BasicAWSCredentials;
import com.amazonaws.client.builder.AwsClientBuilder;
import com.amazonaws.services.s3.AmazonS3;
import com.amazonaws.services.s3.AmazonS3ClientBuilder;
import com.amazonaws.services.s3.model.Bucket;
import com.amazonaws.services.s3.model.S3ObjectSummary;
import java.io.File;
import java.util.ArrayList;
import java.util.List;

/** Keeps documents in S3. */
public class Store {
    private final AmazonS3 s3;

    public Store(String endpoint, String region) {
        s3 = AmazonS3ClientBuilder.standard()
                .withEndpointConfiguration(new AwsClientBuilder.EndpointConfiguration(endpoint, region))
                .withPathStyleAccessEnabled(true)
                .withCredentials(new AWSStaticCredentialsProvider(new BasicAWSCredentials("id", "secret")))
                .build();
    }

    public void save(String bucket, String key, String body) {
        s3.putObject(bucket, key, body);
    }

    public void upload(String bucket, String key, File file) {
        s3.putObject(bucket, key, file);
    }

    public String load(String bucket, String key) {
        try {
            return s3.getObjectAsString(bucket, key);
        } catch (AmazonServiceException e) {
            System.err.println(e.getStatusCode() + " " + e.getErrorCode());
            throw e;
        }
    }

    public List<String> keys(String bucket) {
        List<String> out = new ArrayList<>();
        for (S3ObjectSummary summary : s3.listObjectsV2(bucket).getObjectSummaries()) {
            out.add(summary.getKey() + ":" + summary.getSize());
        }
        return out;
    }

    public List<String> buckets() {
        List<String> names = new ArrayList<>();
        for (Bucket bucket : s3.listBuckets()) {
            names.add(bucket.getName());
        }
        return names;
    }

    public void reset(String bucket, String key) {
        s3.deleteObject(bucket, key);
        s3.copyObject(bucket, key + ".bak", bucket, key);
        s3.deleteBucket(bucket + "-old");
        s3.createBucket(bucket + "-new");
    }
}
