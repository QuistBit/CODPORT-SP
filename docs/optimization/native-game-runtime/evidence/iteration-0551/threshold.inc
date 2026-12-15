/* An immediate child can fill a whole nested graph before the next
 * scheduler boundary. At existing safe statements use the collector's
 * half-arena threshold for that lane. Keep rescan spacing and all guards. */
static int array_container_scan_threshold(const GscRuntime *r) {
    return r->r238_array_value_cow_enabled && r->r243_thread_start_enabled
        ? GSC_ARRAY_CONTAINER_CAPACITY / 2 : GSC_ARRAY_CONTAINER_CAPACITY * 3 / 4;
}
