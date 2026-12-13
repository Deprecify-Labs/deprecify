"""What the JDK provides, so it is never mistaken for an SDK."""

from __future__ import annotations

# Methods every Java object or exception has. Calling them isn't using the SDK.
JDK_METHODS = frozenset(
    {
        "toString",
        "equals",
        "hashCode",
        "getClass",
        "wait",
        "notify",
        "notifyAll",
        "getMessage",
        "getLocalizedMessage",
        "getCause",
        "printStackTrace",
        "getStackTrace",
        "setStackTrace",
        "fillInStackTrace",
        "initCause",
        "addSuppressed",
        "getSuppressed",
    }
)
# Classes a Java file can name without importing them from an SDK: java.lang, plus the
# JDK packages files commonly import with a wildcard. A name in this set is never
# guessed to come from an SDK wildcard import.
_JDK_NAMES = """
    Object String StringBuilder StringBuffer Integer Long Short Byte Double Float Boolean
    Character Number Math StrictMath System Thread Runnable Exception RuntimeException Error
    Throwable Iterable Comparable CharSequence Class ClassLoader Void Enum Record Override
    Deprecated FunctionalInterface SuppressWarnings SafeVarargs IllegalArgumentException
    IllegalStateException NullPointerException UnsupportedOperationException
    InterruptedException IndexOutOfBoundsException ArrayIndexOutOfBoundsException
    ClassCastException NumberFormatException ArithmeticException CloneNotSupportedException
    ReflectiveOperationException ClassNotFoundException SecurityException AutoCloseable
    Process ProcessBuilder Runtime ThreadLocal StackOverflowError OutOfMemoryError
    AssertionError Appendable Readable Cloneable
    List ArrayList LinkedList Map HashMap LinkedHashMap TreeMap Set HashSet LinkedHashSet
    TreeSet Collection Collections Arrays Optional OptionalInt OptionalLong OptionalDouble
    Objects Iterator ListIterator Queue Deque ArrayDeque PriorityQueue Stack Vector Hashtable
    Properties Random Scanner UUID Date Calendar Locale Currency Base64 StringJoiner
    Comparator EnumMap EnumSet NavigableMap SortedMap NavigableSet SortedSet BitSet Timer
    TimerTask NoSuchElementException ConcurrentModificationException Spliterator
    CompletableFuture CompletionStage Future ExecutorService Executors Executor TimeUnit
    ConcurrentHashMap ConcurrentMap CountDownLatch CopyOnWriteArrayList ExecutionException
    TimeoutException Callable ScheduledExecutorService Semaphore BlockingQueue
    LinkedBlockingQueue ArrayBlockingQueue ThreadLocalRandom ForkJoinPool CompletionException
    CancellationException AtomicInteger AtomicLong AtomicBoolean AtomicReference
    Function BiFunction Supplier Consumer BiConsumer Predicate BiPredicate UnaryOperator
    BinaryOperator Stream Collectors IntStream LongStream DoubleStream StreamSupport
    File InputStream OutputStream IOException UncheckedIOException FileInputStream
    FileOutputStream BufferedReader BufferedWriter InputStreamReader OutputStreamWriter Reader
    Writer PrintStream PrintWriter ByteArrayInputStream ByteArrayOutputStream
    FileNotFoundException Serializable Closeable FileReader FileWriter StringReader
    StringWriter EOFException DataInputStream DataOutputStream ObjectInputStream
    ObjectOutputStream RandomAccessFile Console Path Paths Files StandardCharsets Charset
    ByteBuffer StandardOpenOption NoSuchFileException FileSystems DirectoryStream Instant
    Duration LocalDate LocalDateTime LocalTime ZonedDateTime OffsetDateTime ZoneId ZoneOffset
    Period Clock DateTimeFormatter ChronoUnit DateTimeException URI URL URLEncoder URLDecoder
    HttpURLConnection URISyntaxException MalformedURLException InetAddress Socket HttpClient
    HttpRequest HttpResponse BigDecimal BigInteger RoundingMode MathContext Pattern Matcher
    SimpleDateFormat DecimalFormat NumberFormat MessageFormat ParseException MessageDigest
    NoSuchAlgorithmException SecureRandom Connection DriverManager ResultSet
    PreparedStatement Statement SQLException Timestamp Method Field Constructor
    InvocationTargetException Type ParameterizedType Proxy Logger Level
    """
JDK_CLASSES = frozenset(_JDK_NAMES.split())
# JDK wildcard imports whose commonly used classes are all in JDK_CLASSES. Any other
# wildcard import (java.security.*, javax.crypto.*, org.junit.*) makes guessing unsafe.
SAFE_JDK_WILDCARDS = frozenset(
    {
        "java.util",
        "java.util.concurrent",
        "java.util.function",
        "java.util.stream",
        "java.io",
        "java.time",
        "java.nio.file",
    }
)
