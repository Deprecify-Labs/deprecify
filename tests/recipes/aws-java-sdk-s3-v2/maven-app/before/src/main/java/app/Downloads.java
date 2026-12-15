package app;

import com.amazonaws.services.s3.AmazonS3;
import com.amazonaws.services.s3.AmazonS3ClientBuilder;
import com.amazonaws.services.s3.model.S3Object;

/** Reads objects as streams: no rewrite for getObject here yet. */
public class Downloads {
    private final AmazonS3 s3 = AmazonS3ClientBuilder.defaultClient();

    public S3Object open(String bucket, String key) {
        return s3.getObject(bucket, key);
    }
}
