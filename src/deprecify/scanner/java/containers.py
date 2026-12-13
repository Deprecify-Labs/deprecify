"""Containers, streams and futures: what they hold and which methods pass it on."""

from __future__ import annotations

# Containers whose type argument says what they hold.
CONTAINERS = frozenset(
    {
        "List", "ArrayList", "LinkedList", "Collection", "Iterable", "Set", "HashSet",
        "LinkedHashSet", "TreeSet", "SortedSet", "NavigableSet", "Queue", "Deque",
        "ArrayDeque", "Optional", "Stream", "Iterator", "ListIterator",
        "CompletableFuture", "CompletionStage", "Future", "Mono", "Flux",
    }
)  # fmt: skip
# Methods whose lambda is handed the receiver's elements or value:
# list.forEach(x -> ...), future.thenAccept(r -> ...), mono.subscribe(r -> ...).
ELEMENT_LAMBDAS = frozenset(
    {
        "forEach", "forEachOrdered", "forEachRemaining", "filter", "peek", "anyMatch",
        "allMatch", "noneMatch", "takeWhile", "dropWhile", "removeIf", "map", "flatMap",
        "mapToInt", "mapToLong", "mapToDouble", "ifPresent", "ifPresentOrElse",
        "thenAccept", "thenAcceptAsync", "thenApply", "thenApplyAsync", "thenCompose",
        "thenComposeAsync", "whenComplete", "whenCompleteAsync", "handle", "handleAsync",
        "subscribe", "doOnNext", "doOnSuccess", "flatMapMany", "concatMap",
        "flatMapIterable", "mapNotNull", "sorted", "min", "max",
    }
)  # fmt: skip
COMPARATORS = frozenset({"sorted", "min", "max"})  # both lambda parameters are elements
# Methods that keep the receiver's elements: list.stream().filter(...) still holds them.
SAME_ELEMENTS = frozenset(
    {
        "stream", "parallelStream", "iterator", "listIterator", "filter", "sorted",
        "distinct", "limit", "skip", "peek", "takeWhile", "dropWhile", "toList",
        "findFirst", "findAny", "min", "max", "exceptionally", "doOnNext", "doOnSuccess",
        "doOnError", "cache", "log", "timeout", "retry", "subscribeOn", "publishOn",
        "orTimeout", "completeOnTimeout", "toCompletableFuture",
    }
)  # fmt: skip
# Methods that turn elements into something else: after them, the element is unknown.
NEW_ELEMENTS = frozenset(
    {
        "map", "flatMap", "mapToObj", "mapToInt", "mapToLong", "mapToDouble", "thenApply",
        "thenApplyAsync", "thenCompose", "thenComposeAsync", "handle", "handleAsync",
        "collect", "reduce", "flatMapMany", "concatMap", "flatMapIterable", "mapNotNull",
        "then", "thenReturn", "zipWith", "zipWhen", "transform", "collectList",
        "collectMap", "count", "boxed",
    }
)  # fmt: skip
# Methods that hand back one element: list.get(0), optional.orElseThrow(), future.join().
ELEMENT_ACCESSORS = frozenset(
    {
        "get", "getFirst", "getLast", "orElse", "orElseGet", "orElseThrow", "join",
        "block", "blockFirst", "blockLast", "next", "poll",
    }
)  # fmt: skip
# Methods of String, collections, Optional, futures and streams. On a value whose type
# isn't known (`derived`), calling one of these is plain Java, not an SDK use.
JDK_VALUE_METHODS = frozenset(
    {
        "length", "substring", "startsWith", "endsWith", "contains", "isEmpty", "isBlank",
        "trim", "strip", "toUpperCase", "toLowerCase", "split", "charAt", "indexOf",
        "lastIndexOf", "replace", "replaceAll", "replaceFirst", "chars",
        "getBytes", "concat", "equalsIgnoreCase", "compareTo", "compareToIgnoreCase",
        "formatted", "repeat", "lines", "intValue", "longValue", "doubleValue",
        "floatValue", "size", "get", "add", "addAll", "put", "putAll", "remove",
        "removeAll", "containsKey", "containsValue", "keySet", "entrySet", "values",
        "iterator", "forEach", "stream", "parallelStream", "toArray", "subList", "clear",
        "getOrDefault", "computeIfAbsent", "isPresent", "orElse", "orElseGet",
        "orElseThrow", "ifPresent", "ifPresentOrElse", "join", "thenApply", "thenAccept",
        "thenCompose", "whenComplete", "handle", "exceptionally", "hasNext", "next", "map",
        "filter", "flatMap", "anyMatch", "allMatch", "noneMatch", "collect", "sorted",
        "distinct", "limit", "findFirst", "findAny", "toList", "subscribe", "block",
        "doOnNext", "doOnError", "onErrorResume", "flatMapMany",
        # java.nio.ByteBuffer: Azure downloads deliver them
        "array", "remaining", "hasRemaining", "position", "flip", "rewind", "capacity",
    }
)  # fmt: skip
