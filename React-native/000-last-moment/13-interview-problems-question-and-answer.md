# Interview Problems Q&A

## Important scenario Q&A

**Q. An interviewer asks for an offline-first feature at scale. What should your demo show?**

**A.** Show durable edits, optimistic state, replay and a conflict outcome. Demonstrate a lost acknowledgment and duplicate delivery.

## [276. Interview Problem: Build OTP Verification Screen](../13-interview-problems/276-build-otp-screen.md)

**Q1. How would you implement SMS auto-read on Android?**

**A.**

```
Use @react-native-community/sms-retriever or expo-sms
→ App registers as SMS listener with specific hash
→ OTP SMS contains app hash → Android auto-reads it
→ Call startSmsRetriever() → onSmsReceived → parse OTP → fill boxes
iOS: OS shows OTP suggestion above keyboard automatically (no code needed!)
```

**Q2. How do you prevent the timer from causing memory leaks?**

**A.**

```javascript
useEffect(() => {
  startTimer();
  return () => {
    // CLEANUP: Clear interval when component unmounts
    if (timerRef.current) clearInterval(timerRef.current);
  };
}, []);
```

**Q3. How would you handle the case where the user backgrounds the app during the timer?**

**A.**

```
Use AppState to detect when app returns to foreground
Check remaining time: if OTP expired on server, show "OTP expired" state
Adjust timer based on actual elapsed time (Date.now() comparison)
```

**Q4. How do you auto-verify when SMS OTP is received?**

**A.**

```javascript
// When SMS is received and OTP extracted:
const otpFromSMS = extractOTPFromSMS(smsBody);  // "Your OTP is 847293"
const digits = otpFromSMS.split('');
setOtp(digits);
// Trigger verification:
setTimeout(() => verifyOTP(otpFromSMS), 100);
```

**Q.**

Build a complete OTP verification screen as used in Indian fintech/food delivery apps:
- 6-digit OTP input with 6 separate boxes
- Auto-focus next box on digit entry
- Auto-focus previous box on backspace
- SMS auto-fill (handle paste of full OTP)
- Timer countdown (30 seconds) with "Resend OTP" button
- Loading state while verifying
- Error state if OTP is wrong
- On success: navigate to next screen

**A.**

```jsx
import React, { useState, useRef, useEffect, useCallback } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  ActivityIndicator,
  Alert,
  Keyboard,
} from 'react-native';

const OTP_LENGTH = 6;

function OTPVerificationScreen({ navigation, route }) {
  const { phoneNumber } = route.params;  // phone number to display

  // ── State ────────────────────────────────────────────────────────
  const [otp, setOtp] = useState(Array(OTP_LENGTH).fill(''));
  const [timeLeft, setTimeLeft] = useState(30);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const canResend = timeLeft === 0;
  const isComplete = otp.every(d => d !== '');

  // ── Refs ─────────────────────────────────────────────────────────
  // Create refs for all 6 input boxes
  const inputRefs = useRef(
    Array.from({ length: OTP_LENGTH }, () => React.createRef())
  );
  const timerRef = useRef(null);

  // ── Timer ─────────────────────────────────────────────────────────
  const startTimer = useCallback(() => {
    setTimeLeft(30);
    if (timerRef.current) clearInterval(timerRef.current);  // clear previous

    timerRef.current = setInterval(() => {
      setTimeLeft(prev => {
        if (prev <= 1) {
          clearInterval(timerRef.current);  // stop at 0
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
  }, []);

  // Start timer on mount
  useEffect(() => {
    startTimer();
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);  // cleanup!
    };
  }, [startTimer]);

  // ── OTP Input Handlers ────────────────────────────────────────────
  const handleChange = useCallback((text, index) => {
    // Handle paste: if text length > 1, distribute across all boxes
    if (text.length > 1) {
      const digits = text.replace(/[^0-9]/g, '').split('').slice(0, OTP_LENGTH);
      const newOtp = Array(OTP_LENGTH).fill('');
      digits.forEach((d, i) => { newOtp[i] = d; });
      setOtp(newOtp);
      setError(null);

      // Focus last filled box or last box
      const lastIndex = Math.min(digits.length - 1, OTP_LENGTH - 1);
      inputRefs.current[lastIndex]?.current?.focus();

      // Auto-verify if paste filled all 6
      if (digits.length === OTP_LENGTH) {
        Keyboard.dismiss();
        // Auto-verify after small delay (let state settle)
        setTimeout(() => verifyOTP(digits.join('')), 100);
      }
      return;
    }

    // Single digit entry
    const digit = text.replace(/[^0-9]/g, '');  // digits only
    const newOtp = [...otp];
    newOtp[index] = digit;
    setOtp(newOtp);
    setError(null);  // clear error on new input

    if (digit) {
      if (index < OTP_LENGTH - 1) {
        // Move to next box
        inputRefs.current[index + 1]?.current?.focus();
      } else {
        // Last box filled
        Keyboard.dismiss();
      }
    }
  }, [otp]);

  const handleKeyPress = useCallback(({ nativeEvent: { key } }, index) => {
    if (key === 'Backspace') {
      if (!otp[index] && index > 0) {
        // Current box empty → go back to previous
        const newOtp = [...otp];
        newOtp[index - 1] = '';  // clear previous
        setOtp(newOtp);
        inputRefs.current[index - 1]?.current?.focus();
      }
    }
  }, [otp]);

  // ── Verify OTP ────────────────────────────────────────────────────
  const verifyOTP = useCallback(async (otpString) => {
    setLoading(true);
    setError(null);

    try {
      // Simulate API call (replace with real API)
      await new Promise(resolve => setTimeout(resolve, 1500));

      // Simulated: OTP "123456" is correct
      if (otpString === '123456') {
        navigation.replace('Home');  // replace so user can't go back to OTP
      } else {
        setError('Incorrect OTP. Please try again.');
        // Clear OTP on error
        setOtp(Array(OTP_LENGTH).fill(''));
        inputRefs.current[0]?.current?.focus();
      }
    } catch (err) {
      setError('Something went wrong. Please try again.');
    } finally {
      setLoading(false);
    }
  }, [navigation]);

  const handleVerifyPress = useCallback(() => {
    const otpString = otp.join('');
    if (otpString.length !== OTP_LENGTH) return;
    verifyOTP(otpString);
  }, [otp, verifyOTP]);

  // ── Resend OTP ────────────────────────────────────────────────────
  const handleResend = useCallback(async () => {
    if (!canResend) return;

    setOtp(Array(OTP_LENGTH).fill(''));
    setError(null);
    startTimer();
    inputRefs.current[0]?.current?.focus();

    // API call to resend OTP
    try {
      // await resendOTP(phoneNumber);
      Alert.alert('OTP Sent', `New OTP sent to ${phoneNumber}`);
    } catch (err) {
      setError('Failed to resend OTP');
    }
  }, [canResend, phoneNumber, startTimer]);

  // ── Render ────────────────────────────────────────────────────────
  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <View style={styles.content}>
        {/* Header */}
        <Text style={styles.title}>Verify Your Number</Text>
        <Text style={styles.subtitle}>
          Enter the 6-digit code sent to{'\n'}
          <Text style={styles.phone}>+91 {phoneNumber}</Text>
        </Text>

        {/* OTP Boxes */}
        <View style={styles.otpContainer}>
          {otp.map((digit, index) => (
            <TextInput
              key={index}
              ref={inputRefs.current[index]}
              style={[
                styles.otpBox,
                digit ? styles.otpBoxFilled : null,
                error ? styles.otpBoxError : null,
              ]}
              value={digit}
              onChangeText={(text) => handleChange(text, index)}
              onKeyPress={(e) => handleKeyPress(e, index)}
              keyboardType="number-pad"     // number keyboard
              maxLength={OTP_LENGTH}        // allow paste (will handle in onChangeText)
              selectTextOnFocus             // easy correction
              textAlign="center"            // center digit in box
              editable={!loading}           // disable during verify
              caretHidden                   // hide cursor in box
            />
          ))}
        </View>

        {/* Error message */}
        {error && <Text style={styles.errorText}>{error}</Text>}

        {/* Timer / Resend */}
        <View style={styles.timerRow}>
          {canResend ? (
            <TouchableOpacity onPress={handleResend}>
              <Text style={styles.resendText}>Resend OTP</Text>
            </TouchableOpacity>
          ) : (
            <Text style={styles.timerText}>
              Resend OTP in <Text style={styles.timerCount}>{timeLeft}s</Text>
            </Text>
          )}
        </View>

        {/* Verify Button */}
        <TouchableOpacity
          style={[
            styles.verifyButton,
            (!isComplete || loading) && styles.verifyButtonDisabled,
          ]}
          onPress={handleVerifyPress}
          disabled={!isComplete || loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.verifyButtonText}>Verify OTP</Text>
          )}
        </TouchableOpacity>

        {/* Help text */}
        <Text style={styles.helpText}>
          Didn't receive the OTP?{' '}
          <Text style={styles.helpLink} onPress={() => Alert.alert('Support', 'Contact support@app.com')}>
            Get Help
          </Text>
        </Text>
      </View>
    </KeyboardAvoidingView>
  );
}

// ── Styles ────────────────────────────────────────────────────────
const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  content: {
    flex: 1,
    padding: 24,
    paddingTop: 48,
    alignItems: 'center',
  },
  title: {
    fontSize: 26,
    fontWeight: '700',
    color: '#111',
    marginBottom: 8,
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 15,
    color: '#666',
    textAlign: 'center',
    lineHeight: 22,
    marginBottom: 36,
  },
  phone: {
    fontWeight: '600',
    color: '#333',
  },
  otpContainer: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 16,
  },
  otpBox: {
    width: 48,
    height: 56,
    borderWidth: 1.5,
    borderColor: '#ddd',
    borderRadius: 12,
    fontSize: 22,
    fontWeight: '700',
    color: '#111',
    backgroundColor: '#fafafa',
  },
  otpBoxFilled: {
    borderColor: '#f97316',
    backgroundColor: '#fff7ed',
  },
  otpBoxError: {
    borderColor: '#ef4444',
    backgroundColor: '#fef2f2',
  },
  errorText: {
    color: '#ef4444',
    fontSize: 14,
    textAlign: 'center',
    marginBottom: 12,
  },
  timerRow: {
    marginVertical: 20,
  },
  timerText: {
    fontSize: 14,
    color: '#888',
  },
  timerCount: {
    color: '#f97316',
    fontWeight: '600',
  },
  resendText: {
    color: '#f97316',
    fontWeight: '600',
    fontSize: 15,
    textDecorationLine: 'underline',
  },
  verifyButton: {
    width: '100%',
    backgroundColor: '#f97316',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 16,
  },
  verifyButtonDisabled: {
    backgroundColor: '#fdba74',  // lighter orange when disabled
  },
  verifyButtonText: {
    color: '#fff',
    fontSize: 17,
    fontWeight: '700',
  },
  helpText: {
    fontSize: 14,
    color: '#888',
  },
  helpLink: {
    color: '#f97316',
    fontWeight: '500',
  },
});

export default OTPVerificationScreen;
```

## [277. Interview Problem: Build Infinite Scroll Feed](../13-interview-problems/277-build-infinite-scroll.md)

**Q.**

Build a product feed with **infinite scroll** (pagination). When the user reaches the end of the list, automatically load the next page of products. Show a loading spinner at the bottom while fetching. Handle: empty state, error state, pull-to-refresh (resets to page 1), and debounce rapid scroll-end triggers.

**Constraints:**
- FlatList (not ScrollView)
- React.memo on item component
- No duplicate items on re-render
- Loading spinner at bottom during pagination
- Pull to refresh resets the list
- Don't make multiple API calls if already loading

**A.**

```tsx
import React, { useState, useEffect, useCallback, memo } from 'react';
import {
  View,
  Text,
  FlatList,
  Image,
  Pressable,
  StyleSheet,
  ActivityIndicator,
  RefreshControl,
  ListRenderItemInfo,
} from 'react-native';

// ─── TYPES ────────────────────────────────────────────────────────────────────
type Product = {
  id: string;
  name: string;
  price: number;
  image: string;
  category: string;
  rating: number;
  reviewCount: number;
};

type ApiResponse = {
  products: Product[];
  page: number;
  totalPages: number;
  totalCount: number;
};

// ─── MOCK API ─────────────────────────────────────────────────────────────────
const PAGE_SIZE = 10;

async function fetchProducts(page: number): Promise<ApiResponse> {
  // Simulate network delay
  await new Promise(resolve => setTimeout(resolve, 800));

  const totalCount = 47;  // total products in "database"
  const totalPages = Math.ceil(totalCount / PAGE_SIZE);

  // Simulate error on page 3 (for testing error handling)
  // if (page === 3) throw new Error('Network error');

  const startIndex = (page - 1) * PAGE_SIZE;
  const endIndex = Math.min(startIndex + PAGE_SIZE, totalCount);

  const products: Product[] = Array.from(
    { length: endIndex - startIndex },
    (_, i) => ({
      id: `prod-${startIndex + i}`,
      name: `Product ${startIndex + i + 1}`,
      price: 299 + (startIndex + i) * 50,
      image: `https://via.placeholder.com/150?text=P${startIndex + i + 1}`,
      category: ['Electronics', 'Clothing', 'Home', 'Books'][
        (startIndex + i) % 4
      ],
      rating: 3 + ((startIndex + i) % 20) * 0.1,
      reviewCount: 50 + (startIndex + i) * 7,
    })
  );

  return { products, page, totalPages, totalCount };
}

// ─── PRODUCT ITEM (memoized) ─────────────────────────────────────────────────
const ProductItem = memo(function ProductItem({
  item,
  onPress,
}: {
  item: Product;
  onPress: (id: string) => void;
}) {
  return (
    <Pressable style={styles.card} onPress={() => onPress(item.id)}>
      <Image
        source={{ uri: item.image }}
        style={styles.productImage}
        resizeMode="cover"
      />
      <View style={styles.productInfo}>
        <Text style={styles.productName} numberOfLines={2}>
          {item.name}
        </Text>
        <Text style={styles.productCategory}>{item.category}</Text>
        <View style={styles.productMeta}>
          <Text style={styles.productRating}>
            ⭐ {item.rating.toFixed(1)} ({item.reviewCount})
          </Text>
          <Text style={styles.productPrice}>₹{item.price}</Text>
        </View>
      </View>
    </Pressable>
  );
});

// ─── MAIN COMPONENT ──────────────────────────────────────────────────────────
export default function InfiniteScrollFeed() {
  const [products, setProducts] = useState<Product[]>([]);
  const [page, setPage] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // ─── FETCH PRODUCTS ─────────────────────────────────────────────────────────
  const loadProducts = useCallback(async (pageNum: number, isRefresh = false) => {
    try {
      if (pageNum === 1) {
        isRefresh ? setIsRefreshing(true) : setIsLoading(true);
      } else {
        setIsLoadingMore(true);
      }
      setError(null);

      const data = await fetchProducts(pageNum);

      setProducts(prev =>
        pageNum === 1
          ? data.products                           // refresh: replace list
          : [...prev, ...data.products]             // paginate: append
      );

      setPage(pageNum);
      setHasMore(pageNum < data.totalPages);

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load products');
    } finally {
      setIsLoading(false);
      setIsLoadingMore(false);
      setIsRefreshing(false);
    }
  }, []);

  // Initial load
  useEffect(() => {
    loadProducts(1);
  }, [loadProducts]);

  // ─── LOAD MORE (infinite scroll) ────────────────────────────────────────────
  const handleEndReached = useCallback(() => {
    // GUARD: don't fetch if already loading or no more pages
    if (isLoadingMore || isLoading || !hasMore) return;
    loadProducts(page + 1);
  }, [isLoadingMore, isLoading, hasMore, page, loadProducts]);

  // ─── PULL TO REFRESH ────────────────────────────────────────────────────────
  const handleRefresh = useCallback(() => {
    loadProducts(1, true);
  }, [loadProducts]);

  // ─── ITEM PRESS ─────────────────────────────────────────────────────────────
  const handlePress = useCallback((id: string) => {
    console.log('Navigate to product:', id);
    // navigation.navigate('ProductDetail', { productId: id });
  }, []);

  // ─── RENDER ITEM (memoized function) ────────────────────────────────────────
  const renderItem = useCallback(
    ({ item }: ListRenderItemInfo<Product>) => (
      <ProductItem item={item} onPress={handlePress} />
    ),
    [handlePress]
  );

  // ─── KEY EXTRACTOR ──────────────────────────────────────────────────────────
  const keyExtractor = useCallback((item: Product) => item.id, []);

  // ─── FOOTER: loading spinner for pagination ─────────────────────────────────
  const ListFooter = useCallback(() => {
    if (isLoadingMore) {
      return (
        <View style={styles.footerLoader}>
          <ActivityIndicator size="small" color="#e23744" />
          <Text style={styles.footerText}>Loading more...</Text>
        </View>
      );
    }
    if (!hasMore && products.length > 0) {
      return (
        <View style={styles.footerLoader}>
          <Text style={styles.footerText}>
            All {products.length} products loaded
          </Text>
        </View>
      );
    }
    return null;
  }, [isLoadingMore, hasMore, products.length]);

  // ─── EMPTY STATE ────────────────────────────────────────────────────────────
  const ListEmpty = useCallback(() => {
    if (isLoading) return null;  // don't show empty while loading
    return (
      <View style={styles.empty}>
        <Text style={styles.emptyText}>No products found</Text>
      </View>
    );
  }, [isLoading]);

  // ─── ERROR STATE ────────────────────────────────────────────────────────────
  if (error && products.length === 0) {
    return (
      <View style={styles.errorContainer}>
        <Text style={styles.errorText}>{error}</Text>
        <Pressable style={styles.retryButton} onPress={() => loadProducts(1)}>
          <Text style={styles.retryText}>Retry</Text>
        </Pressable>
      </View>
    );
  }

  // ─── INITIAL LOADING ────────────────────────────────────────────────────────
  if (isLoading && products.length === 0) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#e23744" />
        <Text style={styles.loadingText}>Loading products...</Text>
      </View>
    );
  }

  return (
    <FlatList
      data={products}
      renderItem={renderItem}
      keyExtractor={keyExtractor}

      // INFINITE SCROLL
      onEndReached={handleEndReached}
      onEndReachedThreshold={0.5}      // trigger at 50% from bottom

      // PULL TO REFRESH
      refreshControl={
        <RefreshControl
          refreshing={isRefreshing}
          onRefresh={handleRefresh}
          colors={['#e23744']}         // Android spinner color
          tintColor="#e23744"          // iOS spinner color
        />
      }

      // FOOTER & EMPTY
      ListFooterComponent={ListFooter}
      ListEmptyComponent={ListEmpty}

      // PERFORMANCE
      removeClippedSubviews={true}
      initialNumToRender={10}
      windowSize={5}
      maxToRenderPerBatch={5}

      // SEPARATOR
      ItemSeparatorComponent={() => <View style={styles.separator} />}
    />
  );
}

// ─── STYLES ──────────────────────────────────────────────────────────────────
const styles = StyleSheet.create({
  card: {
    flexDirection: 'row',
    backgroundColor: 'white',
    padding: 12,
  },
  productImage: {
    width: 90,
    height: 90,
    borderRadius: 8,
    backgroundColor: '#f0f0f0',
  },
  productInfo: {
    flex: 1,
    marginLeft: 12,
    justifyContent: 'space-between',
  },
  productName: { fontSize: 15, fontWeight: '600', color: '#1a1a1a', lineHeight: 20 },
  productCategory: { fontSize: 12, color: '#888', marginTop: 4 },
  productMeta: { flexDirection: 'row', justifyContent: 'space-between', marginTop: 8 },
  productRating: { fontSize: 13, color: '#666' },
  productPrice: { fontSize: 16, fontWeight: '700', color: '#e23744' },
  separator: { height: 1, backgroundColor: '#f0f0f0' },
  footerLoader: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 20,
    gap: 8,
  },
  footerText: { fontSize: 13, color: '#888' },
  loadingContainer: { flex: 1, justifyContent: 'center', alignItems: 'center', gap: 12 },
  loadingText: { color: '#888', fontSize: 15 },
  errorContainer: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: 32 },
  errorText: { fontSize: 16, color: '#e23744', textAlign: 'center', marginBottom: 16 },
  retryButton: { backgroundColor: '#e23744', paddingHorizontal: 24, paddingVertical: 12, borderRadius: 8 },
  retryText: { color: 'white', fontWeight: '700' },
  empty: { padding: 48, alignItems: 'center' },
  emptyText: { fontSize: 16, color: '#888' },
});
```

## [278. Interview Problem: Build a Bottom Sheet](../13-interview-problems/278-build-bottom-sheet/notes.md)

**Q. Tricky interview question**

The user flicks the sheet down quickly but only moved 20px. Should it close?

**A.** Yes. That is why `pickSnap` uses `y + vy * 120`: velocity is projected forward, so a fast flick lands on the "closed" snap even though the distance is small. A pure distance check feels broken to users.

**Q1. Why `Animated.Value` and not `useState` for position?**

**A.** State updates re-render React on every frame; `Animated.Value` updates the view directly (and with `useNativeDriver: true` on the UI thread).

**Q2. Why is `useNativeDriver: true` allowed here?**

**A.** We only animate `transform` and `opacity`, which the native driver supports. Layout props (height, top) are not supported.

**Q3. How do you stop a running spring when the user touches again?**

**A.** `translateY.stopAnimation()` in `onPanResponderGrant`, and read the live value from a ref kept up to date by `addListener`.

**Q4. How do you make it respond to screen rotation?**

**A.** Use `useWindowDimensions()`; positions are derived from the height and recomputed with `useMemo`.

**Q5. Reanimated vs Animated for this?**

**A.** Reanimated 3 runs gestures and animation fully on the UI thread (smoother, no bridge); `Animated + PanResponder` is fine for simple sheets and needs no install.

**Q.**

Build a reusable `<BottomSheet>` that:
- opens and closes from a `visible` prop and calls `onClose` when it is closed
- has two snap points (40% and 85% of screen height) and snaps to the nearest one after a drag
- follows the finger while dragging and respects release velocity (flick)
- dims the background (backdrop) and closes on backdrop tap
- works on both platforms (shadow on iOS, `elevation` on Android)

**A.**

```
STATE (refs, not React state - we do not want re-render on every pixel):
  translateY   Animated.Value   -> 0 = fully open, sheetH = hidden below screen
  currentY     number ref       -> plain copy of translateY (PanResponder reads it)
  startY       number ref       -> translateY when finger touched

SNAP POSITIONS:
  sheetH      = screenH * biggest snap          (sheet is as tall as the biggest snap)
  position(f) = sheetH - screenH * f            (f = 0.85 -> 0, f = 0.4 -> bigger = lower)
  closed      = sheetH

GESTURE:
  grant   -> stop spring, remember startY
  move    -> translateY = clamp(startY + dy)
  release -> pickSnap(y, velocity) -> Animated.spring to that position
             if the target is "closed" -> onClose()
```

## [279. Interview Problem: Build a Swipeable Card (Tinder style)](../13-interview-problems/279-build-swipeable-card/notes.md)

**Q. Tricky interview question**

The user drags only 40px right but very fast. Which direction? What if they drag 150px right slowly on a 400px screen?

**A.** 40px fast -> `fast && dx > 20` -> 'right'. 150px slow -> threshold is 120px, 150 > 120 -> also 'right'. 100px slow -> null (spring back). Velocity gives short flicks the same power as long drags.

**Q1. Why `Animated.ValueXY`?**

**A.** It holds x and y together, and works with `Animated.event` and `getTranslateTransform`.

**Q2. How do you rotate based on position?**

**A.** `interpolate` pos.x from `[-width, 0, width]` to `['-15deg','0deg','15deg']`.

**Q3. Why separate `decideSwipe`?**

**A.** Pure logic = easy unit tests, no gesture system needed.

**Q4. How to show the next card behind?**

**A.** Render the next card below with `scale` interpolated from `abs(pos.x)`.

**Q5. Reanimated alternative?**

**A.** `Gesture.Pan()` + `useSharedValue` + `withSpring` keeps everything on the UI thread.

**Q.**

Build a deck of cards. Swipe right = save, swipe left = skip. While dragging the card must rotate slightly and show a LIKE or NOPE label. Release rules: far enough or fast enough -> fly away and call `onSwipe`; else spring back. A vertical `ScrollView` around the card must not be blocked.

**A.**

```
Animated.ValueXY pos         -> card position
rotate = pos.x -> [-width..width] => [-15deg..15deg]
likeOpacity = pos.x 0 -> 30% width => 0 -> 1
nopeOpacity = pos.x -30% width -> 0 => 1 -> 0

decideSwipe(dx, vx, width):
   dx > 30% width  OR (fast flick AND dx > 20)  -> 'right'
   dx < -30% width OR (fast flick AND dx < -20) -> 'left'
   else null -> spring back
```

## [280. Interview Problem: Build a Drag and Drop (Reorderable) List](../13-interview-problems/280-build-drag-and-drop-list/notes.md)

**Q. Tricky interview question**

A row is dragged 100px down with row height 56px, starting at index 1 in a 4-item list. Where does it land? What if the drag is 500px?

**A.** `round(100/56) = 2` -> index 3 (the last). 500px -> `round(8.9) = 9` -> 10 -> clamped to 3. The clamp stops the row from leaving the list.

**Q1. Why keep reorder logic outside the component?**

**A.** It is pure, so it is unit-testable and reusable (also for keyboard / a11y "move up").

**Q2. How do you show a placeholder gap while dragging?**

**A.** Track the live target index (`onMove`) and offset other rows by +/- ROW_H with `Animated` or `LayoutAnimation`.

**Q3. Variable row heights?**

**A.** Measure each row with `onLayout`, store cumulative offsets, find the target index by comparing the drop Y with offsets.

**Q4. How to persist the order?**

**A.** Save array of ids (AsyncStorage locally, API call on `onMoveEnd`) — optimistic update, revert on failure.

**Q5. Accessibility?**

**A.** Add "Move up / Move down" `accessibilityActions` since drag gestures are hard for screen readers.

**Q.**

Render rows with a drag handle. Dragging the handle moves the row with the finger. On release compute the target index from the distance moved and reorder the array immutably. Lock the parent scroll while dragging. Keep the logic testable.

**A.**

```
reorder.js (PURE):
  targetIndex(start, dy, rowH, length) = clamp(start + round(dy / rowH), 0, length-1)
  moveItem(list, from, to) -> NEW array (splice out, splice in)

DragDropList.jsx:
  Row: Animated.Value dy + PanResponder on the HANDLE
  grant   -> active=true, ScrollView scrollEnabled=false
  move    -> dy follows finger
  release -> to = targetIndex(...), reset dy, onMoveEnd(index, to)
  key = `${id}-${index}` so a Row (and its PanResponder closure) is rebuilt after each reorder
```

## [281. Interview Problem: Build Pull to Refresh](../13-interview-problems/281-build-pull-to-refresh/notes.md)

**Q. Tricky interview question**

User pulls to refresh but the empty-state list does not respond. Why?

**A.** If `ListEmptyComponent` is small and the list content is shorter than the screen, there is nothing to scroll, so pull does not trigger on some platforms. Fix: `contentContainerStyle={{ flexGrow: 1 }}` so the content fills the screen (done in our file). Hindi: खाली लिस्ट छोटी होती है तो scroll नहीं होता, इसलिए `flexGrow: 1` दो।

**Q1. Is `refreshing` controlled or uncontrolled?**

**A.** Controlled. You own the boolean; RefreshControl only shows it. If you do not update it the spinner will snap back (iOS) or stay (Android).

**Q2. Difference between pull to refresh and infinite scroll?**

**A.** Refresh replaces data from page 1 at the top. Infinite scroll appends next pages at the bottom.

**Q3. Can FlatList have `onRefresh` and `refreshing` props directly?**

**A.** Yes, FlatList has shortcut props `onRefresh` + `refreshing`. Use `refreshControl` when you need colours/offset.

**Q4. How to avoid double refresh calls?**

**A.** Ignore onRefresh while `refreshing` is true, or keep a ref lock.

**Q5. How to refresh on screen focus too?**

**A.** With React Navigation use `useFocusEffect` and call the same load function.

## [282. Interview Problem: Build Infinite Scroll FlatList](../13-interview-problems/282-build-infinite-scroll-flatlist/notes.md)

**Q. Tricky interview question**

`onEndReached` fires immediately on first render with an empty list and loads page 2 before page 1 finishes. Why?

**A.** An empty list is 'already at the end', so onEndReached fires. Guard with the loading lock/ref and `hasMore`; also do not call loadMore from both useEffect and onEndReached without the guard. Hindi: खाली लिस्ट पहले से 'end' पर होती है, इसलिए guard ज़रूरी है।

**Q1. Why React.memo on the row?**

**A.** Each append re-renders the list; memo skips rows whose props did not change.

**Q2. What does onEndReachedThreshold mean?**

**A.** Distance from the end as a multiple of visible length, e.g. 0.5 means half a screen.

**Q3. Offset vs cursor pagination?**

**A.** Offset (`page=2`) can duplicate/skip if data changes; cursor (`after=id`) is stable. Use cursor for feeds.

**Q4. How to refresh too?**

**A.** Add RefreshControl and reset page to 1, replace list.

**Q5. ScrollView vs FlatList here?**

**A.** FlatList virtualizes rows; ScrollView renders all and will lag.

## [283. Interview Problem: Build Image Picker + Preview](../13-interview-problems/283-build-image-picker-preview/notes.md)

**Q. Tricky interview question**

Same code worked on SDK 49 but `result.cancelled` is undefined on SDK 52. Why?

**A.** The property was renamed to `canceled` (and `uri` moved into `assets[]`) in SDK 48+. Old checks `if (!result.cancelled)` are always truthy so you read undefined assets. Hindi: नाम बदल गया — `canceled` और `assets[0].uri` इस्तेमाल करो।

**Q1. Does Android 13+ need storage permission for picking?**

**A.** No, the system photo picker returns a temporary read grant.

**Q2. How to allow multiple images?**

**A.** `allowsMultipleSelection: true` and `selectionLimit`; read all `result.assets`.

**Q3. Why is the URI not uploadable directly?**

**A.** It is a local `file://` / content URI; send via FormData with name and type.

**Q4. expo-image-picker vs react-native-image-picker?**

**A.** First is Expo module; second is community bare module with different options.

**Q5. How to compress?**

**A.** `quality` option or expo-image-manipulator.

## [284. Interview Problem: Build Custom Camera Screen](../13-interview-problems/284-build-custom-camera-screen/notes.md)

**Q. Tricky interview question**

Preview is black on Android after permission was just granted. Why?

**A.** The component mounted before permission granted state propagated, or another screen holds the camera. Render CameraView only after `permission.granted`, and unmount it on blur. Hindi: permission मिलने के बाद ही CameraView दिखाओ।

**Q1. Why `useRef` for camera?**

**A.** Methods like takePictureAsync live on the instance.

**Q2. How to save to gallery?**

**A.** expo-media-library `saveToLibraryAsync(uri)` (needs its own permission).

**Q3. Camera vs ImagePicker?**

**A.** ImagePicker uses system UI; Camera gives custom UI.

**Q4. How to record video?**

**A.** `recordAsync()` and `stopRecording()` with microphone permission.

**Q5. How to reduce memory?**

**A.** Lower `quality`, set `skipProcessing`, use smaller picture size.

## [285. Interview Problem: Build a Map with Markers](../13-interview-problems/285-build-maps-with-markers/notes.md)

**Q. Tricky interview question**

The map shows grey tiles on Android but works on iOS. Why?

**A.** iOS uses Apple Maps (no key). Android uses Google Maps, which needs a valid API key with "Maps SDK for Android" enabled (and correct SHA-1 / package restrictions). A missing or restricted key gives a grey map.

**Q1. `region` vs `initialRegion`?**

**A.** `region` is controlled (you must update it on every change); `initialRegion` is only the starting view.

**Q2. What do latitudeDelta / longitudeDelta mean?**

**A.** Visible span in degrees; smaller = more zoom.

**Q3. How to fit all markers?**

**A.** `mapRef.current.fitToCoordinates(coords, { edgePadding })`.

**Q4. How to show the user's location?**

**A.** Ask permission (`expo-location`), then `showsUserLocation`.

**Q5. Many markers are slow, what do you do?**

**A.** Cluster, render only visible ones, `tracksViewChanges={false}`, avoid heavy custom views.

**Q.**

Render a `MapView` centred on Delhi with 3 restaurant markers. Tapping a marker highlights it (colour change), animates the camera to it and shows a bottom card with its name.

**A.**

```
Data: [{ id, name, lat, lng }]
MapView (flex: 1, must have size!) + ref -> mapRef.animateToRegion(...)
Marker per item: coordinate, title, onPress, pinColor
state: selected -> highlight + bottom card
```

## [286. Interview Problem: Build a Chat UI (WhatsApp style)](../13-interview-problems/286-build-chat-ui-whatsapp-style/notes.md)

**Q. Tricky interview question**

You use `inverted` and render messages oldest-first. What happens?

**A.** Newest-at-top. `inverted` flips the list, so index 0 is drawn at the bottom. Data must be newest-first, and "load more history" is `onEndReached` (which is now the visual top).

**Q1. Why `inverted`?**

**A.** Starts at the bottom, new messages appear without scrolling, keyboard friendly.

**Q2. How do you add real-time messages?**

**A.** WebSocket / Firebase listener appends to state; dedupe by id.

**Q3. How do you avoid duplicate sends on a flaky network?**

**A.** Client-generated id, "sending" status, server idempotency.

**Q4. How to group by date?**

**A.** Insert separator items into the data or use `SectionList` (inverted).

**Q5. Performance with thousands of messages?**

**A.** memo rows, `getItemLayout` if fixed height, `windowSize`, pagination.

**Q.**

Build a chat screen: bubbles with time, mine vs theirs styles, an inverted list anchored to the bottom, a multiline input with Send button, empty messages ignored, and the input must not be hidden by the keyboard on iOS or Android.

**A.**

```
messages: NEWEST FIRST  (index 0 = bottom, because FlatList is `inverted`)
send: trim -> ignore empty -> [new, ...prev] -> clear input
MessageBubble = React.memo (only new rows render)
KeyboardAvoidingView: behavior='padding' on iOS, none on Android (window resizes)
keyboardShouldPersistTaps='handled' so Send works with one tap
```

## [287. Interview Problem: Build an Animated Splash Screen](../13-interview-problems/287-build-animated-splash-screen/notes.md)

**Q. Tricky interview question**

Why do we `return null` while `!ready` instead of rendering the animated splash right away?

**A.** The native splash is still visible and covers the screen. Rendering our animation underneath would run it where the user cannot see it. We start the animation only after the native splash is gone (`hideAsync` in `onLayout`), or the user misses the first frames. (In this sample the animation starts when `ready` becomes true and the view is laid out; for strict ordering, start it inside `onLayout` after `hideAsync` resolves.)

**Q1. Native splash vs JS splash?**

**A.** Native is shown by the OS before JS loads (static). JS splash runs after the bundle loads (animated).

**Q2. What does `preventAutoHideAsync` do?**

**A.** Stops the native splash from hiding when the first screen renders, until you call `hideAsync`.

**Q3. Why `useNativeDriver: true`?**

**A.** Opacity/transform animations then run on the UI thread, so they stay smooth even if JS is busy.

**Q4. Where would Lottie fit?**

**A.** Replace the `Animated` logo with `lottie-react-native` (`npx expo install lottie-react-native`) and call `onFinish` in its `onAnimationFinish`.

**Q5. How to handle errors while loading?**

**A.** `try/catch/finally` and still hide the splash, optionally show an error screen.

**Q.**

Keep the native splash until assets are ready, hide it smoothly (no flicker), play a logo fade/scale animation in the same background colour, then render children. The animation must not start before the native splash is gone.

**A.**

```
module level : SplashScreen.preventAutoHideAsync()
ready        : after loading assets/tokens (try/finally so we never get stuck)
render null  : while !ready (native splash is still visible)
onLayout     : when our view is laid out and ready -> SplashScreen.hideAsync()
animDone     : Animated.sequence(fade+spring in, delay, fade out).start(() => setAnimDone(true))
```

## [288. Interview Problem: Build a Skeleton Loader](../13-interview-problems/288-build-skeleton-loader/notes.md)

**Q. Tricky interview question**

Why is `Animated.loop` run in `useEffect` with cleanup, and what happens without cleanup after the screen unmounts?

**A.** `Animated.loop` keeps scheduling frames forever. Without `loop.stop()` the animation keeps running on a detached value, wasting CPU and possibly warning about updates on unmounted components. The cleanup stops it when the skeleton disappears.

**Q1. Skeleton vs spinner?**

**A.** Skeleton conveys structure and feels faster; spinner is fine for short, unknown-shape actions (button submit).

**Q2. Why `useNativeDriver: true`?**

**A.** Opacity is supported natively; it runs off the JS thread.

**Q3. How to make shimmer?**

**A.** A `LinearGradient` wider than the box, animate `translateX`, clip with `overflow: 'hidden'`.

**Q4. Many skeleton items — performance?**

**A.** One shared `Animated.Value` for all boxes instead of one per box.

**Q5. Accessibility?**

**A.** Mark the container `accessibilityLabel="Loading"` / `accessibilityState={{ busy: true }}`.

**Q.**

Build a reusable pulsing `SkeletonBox`, compose a restaurant-card skeleton from it, show 4 skeletons while the list loads (about 1.5 s fake API), then swap to the real `FlatList`. Animations must stop on unmount.

**A.**

```
SkeletonBox: Animated.Value opacity, loop(sequence(0.4 -> 1 -> 0.4)), stop on unmount
RestaurantCardSkeleton: same sizes as the real card (image 140, title 18, subtitle 14)
Screen: data === null -> 4 skeletons ; else FlatList
```

## [289. Interview Problem: Build a Custom Tab Bar](../13-interview-problems/289-build-custom-tab-bar/notes.md)

**Q. Tricky interview question**

The user taps the already active tab. Why does the code skip `navigate`?

**A.** Navigating to the focused route does nothing useful and could reset nested stacks unexpectedly. Libraries emit `tabPress` and screens decide what to do (scroll to top, pop to top). `!focused && !event.defaultPrevented` keeps that contract.

**Q1. What props does `tabBar` receive?**

**A.** `state`, `descriptors`, `navigation`, `insets`.

**Q2. How do you add a centre floating button?**

**A.** Render the middle item differently (bigger, absolute, negative margin) but keep it a normal route or call a modal action.

**Q3. How do you show a badge?**

**A.** `options.tabBarBadge` from `descriptors[route.key].options` and render it.

**Q4. Why `useSafeAreaInsets`?**

**A.** Bottom bar must clear the home indicator / gesture area.

**Q5. Custom bar vs `screenOptions` styling?**

**A.** Use `screenOptions` for colours / icons; custom `tabBar` for layout/animation changes.

**Q.**

Build a tab bar with 3 tabs. Highlight the focused tab, support `tabPress` event interception, long press, accessibility, and add safe-area padding at the bottom (home indicator / gesture bar).

**A.**

```
<Tab.Navigator tabBar={(props) => <CustomTabBar {...props} />}>

CustomTabBar({ state, descriptors, navigation }):
  state.routes[]   -> list of tabs
  state.index      -> focused tab index
  descriptors[key].options -> label / title
  press:  emit 'tabPress' (canPreventDefault) -> if !focused && !defaultPrevented -> navigate
```

## [290. Interview Problem: Build Drawer Navigation](../13-interview-problems/290-build-drawer-navigation/notes.md)

**Q. Tricky interview question**

The app crashes only in a release build with a message about gesture handler / reanimated, but runs in dev. Why?

**A.** Dev mode can mask a missing setup. A release build exposes a missing `import 'react-native-gesture-handler'` at the top of the entry file or a missing Reanimated babel plugin (needs the cache reset). Also check that you did a native rebuild after installing the libraries.

**Q1. `drawerType` options?**

**A.** `front`, `back`, `slide`, `permanent` (for large screens/tablets).

**Q2. How to open the drawer from code?**

**A.** `navigation.openDrawer()` / `toggleDrawer()` / `closeDrawer()`.

**Q3. Why `DrawerContentScrollView`?**

**A.** Scrolls long menus and applies safe-area padding.

**Q4. Drawer + tabs together?**

**A.** Tab navigator as a screen inside the drawer (or the reverse), depending on the main flow.

**Q5. How to disable the swipe gesture?**

**A.** `swipeEnabled: false` in `screenOptions`.

**Q.**

Create a drawer with 3 screens, a profile header (name + phone), the standard item list, and a custom "Logout" action that closes the drawer. Drawer should slide over the content (width 280).

**A.**

```
createDrawerNavigator + drawerContent={(props) => <CustomDrawerContent {...props} />}
CustomDrawerContent:
   DrawerContentScrollView  (scroll + safe-area handled)
     header (profile)
     DrawerItemList  (auto items from screens)
     DrawerItem      (extra action: Logout)
screenOptions: drawerType 'front' | 'slide', drawerStyle width
```

## [291. Interview Problem: Build an Offline-First App](../13-interview-problems/291-build-offline-first-app/notes.md)

**Q. Tricky interview question**

Two todos are queued, #1 fails permanently on the server (validation error). What does this `flush` do, and is it a problem?

**A.** It keeps #1 in `remaining` and keeps sending #2, so #1 is retried forever and the order is no longer strictly preserved. For permanent errors (4xx) you should drop or mark the action as "dead" and show the user; for transient errors (network / 5xx) retry with backoff. If order matters strictly, stop at the first failure.

**Q1. Offline-first vs offline-support?**

**A.** Offline-first reads/writes local first and syncs later; offline-support just caches for reading.

**Q2. How to resolve conflicts?**

**A.** Last-write-wins with timestamps, version numbers, or CRDTs for collaborative data.

**Q3. Why inject `storage` into `createSyncQueue`?**

**A.** Easy unit tests with a fake in-memory storage, no device needed.

**Q4. How to avoid duplicate sends?**

**A.** Stable action `id` + idempotent endpoint + a lock around `flush`.

**Q5. AsyncStorage vs SQLite vs MMKV?**

**A.** AsyncStorage = simple key-value, async; MMKV = very fast sync key-value; SQLite = relational queries / large data.

**Q.**

Build a todo list that: shows cached todos instantly on launch; lets the user add todos offline (optimistic UI); stores unsent actions in a persistent queue; shows an "Offline" banner with pending count; flushes the queue in order when internet returns; keeps failed items for retry.

**A.**

```
Local cache  : AsyncStorage 'todos_cache'   (what the UI shows)
Queue        : AsyncStorage 'pending_actions' [{ type, payload, id }]  (what the server has not seen)
NetInfo      : addEventListener -> isOnline -> flush()
Optimistic   : update state + cache first, enqueue second
syncQueue.js : createSyncQueue(storage, sendToServer)  -> read / enqueue / flush
```

## [292. Interview Problem: Build a Push Notification Handler](../13-interview-problems/292-build-push-notification-handler/notes.md)

**Q. Tricky interview question**

A user taps a notification while the app is killed. Which listener runs?

**A.** The response listener is not registered yet (JS was not running). On launch you read `getLastNotificationResponseAsync()` (or `useLastNotificationResponse`) to get that tap, then navigate. Navigation must wait until the navigator is ready.

**Q1. Local vs remote notification?**

**A.** Local is scheduled by the app on the device; remote comes through FCM/APNs from a server.

**Q2. Expo push token vs FCM token?**

**A.** Expo token is an Expo-service id (backend calls Expo push API); `getDevicePushTokenAsync` returns the raw FCM/APNs token.

**Q3. Foreground behaviour?**

**A.** The OS does not show notifications in the foreground by default; `setNotificationHandler` decides.

**Q4. Data vs notification messages?**

**A.** Notification messages are displayed by the OS; data-only messages need app code (and may be limited in the background, especially on iOS).

**Q5. How do you deep-link from a tap?**

**A.** Put a screen/id in `data`, read it in `onOpen`, then `navigation.navigate` (or a `url` with Expo Router).

**Q.**

Write a hook `useNotificationHandler(onOpen, onToken)` that: creates an Android channel; requests permission; gets an Expo push token (device only); shows notifications in the foreground; calls `onOpen(data)` when a notification is tapped, including when the tap launched a killed app; removes all listeners on unmount.

**A.**

```
Module level : Notifications.setNotificationHandler  (foreground display rules)
registerForPush():
   Android -> setNotificationChannelAsync('default')   (before permission on Android 13+)
   Device.isDevice? -> getPermissionsAsync -> requestPermissionsAsync -> getExpoPushTokenAsync({projectId})
Hook (useEffect once):
   addNotificationReceivedListener          (foreground arrival)
   addNotificationResponseReceivedListener  (user tapped)
   getLastNotificationResponseAsync         (app killed -> opened by tap)
   cleanup: subscription.remove()
```

## [293. Interview Problem: Build a QR Code Scanner](../13-interview-problems/293-build-qr-code-scanner/notes.md)

**Q. Tricky interview question**

You set `scanned` in state and hide the handler when it is truthy, yet two alerts still appear. Why?

**A.** State updates are asynchronous and batched, so the camera may call `onBarcodeScanned` again before the re-render removes the handler. A `useRef` lock changes immediately and blocks the second call.

**Q1. Why is `CameraView` used instead of `expo-barcode-scanner`?**

**A.** Barcode scanning moved into `expo-camera` (SDK 51+); the old package was deprecated/removed.

**Q2. How to scan only a region?**

**A.** Library support is limited; commonly you validate the corner points, or use Vision Camera frame processors.

**Q3. How do you handle a denied permission?**

**A.** Show an explanation and `Linking.openSettings()` when `canAskAgain` is false.

**Q4. Security risks?**

**A.** Malicious links, phishing UPI requests; validate the scheme/host and always confirm.

**Q5. Torch / front camera?**

**A.** `enableTorch` prop and `facing="front" | "back"` on `CameraView`.

**Q.**

Build a scanner that asks for camera permission, scans only QR codes, ignores duplicate scan callbacks (they fire many times per second), shows a result card with "Scan again", confirms before opening a web link, and never opens arbitrary URL schemes automatically.

**A.**

```
useCameraPermissions() -> null (loading) | {granted:false} -> ask UI | {granted:true} -> camera
CameraView barcodeScannerSettings={{ barcodeTypes: ['qr'] }}
onBarcodeScanned: ref lock (sync, state is too slow) -> setScanned -> validate -> Alert
scanned truthy -> onBarcodeScanned={undefined} (stop listening)
reset: unlock + clear result
```

## [294. Build Dark Mode Toggle](../13-interview-problems/294-build-dark-mode-toggle/notes.md)

**Q. Tricky interview question**

**Q:** User picked "System". Phone is Light. User switches phone to Dark while app is in the background and returns. Does your UI update without restart?

**A.** Yes, because `useColorScheme()` is a hook subscribed to Appearance changes, so ThemeProvider re-renders and `effective` recomputes. If we had used `Appearance.getColorScheme()` once it would NOT update. Also note: `useColorScheme()` can return `null` on some devices, so we fall back to `'light'`.

**Q1. Difference between `useColorScheme` and `Appearance`?**

**A.** `useColorScheme` is a hook that re-renders on change. `Appearance.getColorScheme()` is a one-time read; `Appearance.addChangeListener` is the manual subscription. Prefer the hook inside components.

**Q2. Why Context and not props?**

**A.** Theme is needed by almost every component; Context avoids prop drilling.

**Q3. Why AsyncStorage?**

**A.** Context lives in memory and resets on restart. AsyncStorage persists the choice on disk. For large/fast data use MMKV.

**Q4. How do you avoid the light flash on startup?**

**A.** Delay rendering (or keep splash screen via `expo-splash-screen`) until the saved mode is loaded.

**Q5. How would you theme React Navigation?**

**A.** Pass `theme={isDark ? DarkTheme : DefaultTheme}` (from `@react-navigation/native`) to `NavigationContainer`.

## [295. Build Multi-Language App](../13-interview-problems/295-build-multi-language-app/notes.md)

**Q. Tricky interview question**

**Q:** User sets app language to Hindi, kills the app and reopens. Phone language is English. Which language shows, and for how long might the wrong one flash?

**A.** Saved Hindi should win. But AsyncStorage is async, so `init` starts with the device language (English) and `loadSavedLanguage()` switches to Hindi a few milliseconds later - a visible flash. Fix: load the saved language before rendering (keep the splash screen visible via `expo-splash-screen` until `loadSavedLanguage()` resolves) or init i18n inside an async bootstrap.

**Q1. What is i18n vs l10n?**

**A.** i18n (internationalization) = preparing the app to support many languages (keys, no hard-coded text). l10n (localization) = adding actual translations/formats for a region.

**Q2. How to format dates, currency (Rs) per locale?**

**A.** `Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })` - Hermes supports Intl on modern RN. Verify on old Android versions.

**Q3. How to handle RTL languages?**

**A.** `I18nManager.allowRTL(true)`, `I18nManager.forceRTL(true)` then restart the app; use `marginStart/End` instead of left/right.

**Q4. i18next vs expo-localization?**

**A.** expo-localization only tells you the device locale/region. i18next does translation lookup, plurals, interpolation. They are used together.

**Q5. How to load translations lazily for 10 languages?**

**A.** Use `i18next-http-backend` or dynamic `import()` of JSON then `i18n.addResourceBundle(lang, 'translation', data)`.

## [296. Interview Problem: Build a Custom Hook — useLocation](../13-interview-problems/296-build-custom-hook-uselocation/notes.md)

**Q. Tricky interview question**

In `watch` mode the effect awaits `watchPositionAsync`. If the user leaves the screen before the promise resolves, what leaks and how does this hook handle it?

**A.** The subscription is created after the cleanup already ran, so `subRef.current?.remove()` in cleanup found nothing, and tracking would continue forever. The hook checks `if (!mounted.current) subRef.current.remove()` right after the await, closing that gap. (Small caveat: in watch mode the `setError('Location permission denied')` call is not guarded by `mounted`; wrap it the same way in production.)

**Q1. Why a custom hook?**

**A.** Reuse stateful logic, keep screens simple, test it once.

**Q2. One-time vs watch?**

**A.** `getCurrentPositionAsync` once; `watchPositionAsync` for continuous updates with time/distance filters.

**Q3. Why `useCallback` for `refresh` / `requestPermission`?**

**A.** They are effect dependencies; stable identities prevent the effect from re-running every render.

**Q4. How to test the hook?**

**A.** Mock `expo-location` and use `renderHook` from `@testing-library/react-native`.

**Q5. Foreground vs background permission?**

**A.** Foreground works while the app is visible; background needs separate permission, task manager and a justification.

**Q.**

Write `useLocation({ watch })`: ask foreground permission; one-time fetch by default; optional live tracking every 5 s / 10 m; expose `refresh()`; report errors (permission denied, GPS off); never set state after unmount; stop tracking on unmount. The screen must offer "Open Settings" after a denial.

**A.**

```
state: coords, error, loading, permission ('undetermined' | 'granted' | 'denied')
refs : subRef (watch subscription), mounted (avoid setState after unmount)
requestPermission() -> Location.requestForegroundPermissionsAsync()
refresh()           -> permission -> getCurrentPositionAsync -> setCoords   (try/catch/finally loading)
useEffect:
   watch=false -> refresh() once
   watch=true  -> watchPositionAsync(options, cb) ; cleanup -> subscription.remove()
```

## [297. Build Custom Hook — useCamera](../13-interview-problems/297-build-custom-hook-usecamera/notes.md)

**Q. Tricky interview question**

**Q:** In `takePhoto` the `busy` check reads state. User taps Capture twice within the same frame. Can two photos still be taken?

**A.** Yes, possibly. `busy` is state, so `setBusy(true)` is applied on the next render; two taps in the same event batch both read `busy === false` from the same closure. The button `disabled={busy}` only helps after the re-render. A safer guard is a ref: `const busyRef = useRef(false); if (busyRef.current) return; busyRef.current = true;` and reset it in `finally`. Refs update synchronously.

**Q1. Why a custom hook instead of a component?**

**A.** A hook shares logic (state, effects, refs) without UI. A component shares UI. Several different screens with different UI can reuse the same `useCamera`.

**Q2. Rules of hooks that apply here?**

**A.** Call hooks only at the top level and only from components or other hooks. `useCamera` calls `useRef`, `useState`, `useCallback` unconditionally.

**Q3. Why `useCallback` on `toggleFacing` / `takePhoto`?**

**A.** Stable function identity avoids re-rendering memoized children and unnecessary effect re-runs. Note `takePhoto` changes when `busy` changes because it is in the dependency list.

**Q4. How do you get a smaller image for upload?**

**A.** `takePictureAsync({ quality: 0.7 })` compresses JPEG; for resize use `expo-image-manipulator` after capture. Smaller files upload faster on 4G.

**Q5. How would you test the hook?**

**A.** Mock `expo-camera`, then use `renderHook` from `@testing-library/react-native` and call `act(() => result.current.toggleFacing())`.

## [298. Build Custom Hook — useNetInfo](../13-interview-problems/298-build-custom-hook-usenetinfo/notes.md)

**Q. Tricky interview question**

**Q:** Phone is on wifi, but the router has no internet. What do `isConnected` and `isInternetReachable` say, and does our `isOffline` show the banner?

**A.** `isConnected` is `true` (joined wifi) and `isInternetReachable` becomes `false` after NetInfo's reachability ping fails (it may be `null` for a moment first). `isOffline = isConnected === false || isInternetReachable === false` is therefore `true`, so the banner shows once reachability is known. During the brief `null` period we assume online - a trade-off to avoid false alarms.

**Q1. `NetInfo.fetch()` vs `addEventListener` vs `useNetInfo`?**

**A.** `fetch()` = one-time Promise. `addEventListener` = subscription for changes (returns unsubscribe). `useNetInfo()` = hook wrapper that re-renders on change.

**Q2. Why start with `isConnected: true`?**

**A.** To avoid a flash of the offline banner at launch before the first event arrives. The first callback corrects the state immediately.

**Q3. How do you queue actions while offline?**

**A.** Save them in AsyncStorage/SQLite and replay when `isOffline` flips to false (see topic 291, offline-first app).

**Q4. Many components use the hook. Is that many listeners?**

**A.** Yes, one per component. For many consumers, subscribe once in a context provider and share the value.

**Q5. Can you detect slow network?**

**A.** Partly: `type: 'cellular'` with `details.cellularGeneration` ('2g'/'3g'/'4g'). For real speed, measure request time yourself.

## [299. Build Custom Hook — useNotification](../13-interview-problems/299-build-custom-hook-usenotification/notes.md)

**Q. Tricky interview question**

**Q:** The app is **killed** and a push arrives. The user taps it. Does `addNotificationResponseReceivedListener` fire?

**A.** Not by itself - the listener is registered only after the JS bundle starts, which is after the tap launched the app. Use `Notifications.getLastNotificationResponseAsync()` (or the `useLastNotificationResponse()` hook) on startup to read the tap that launched the app. Our hook covers foreground and background taps; cold-start taps need that extra call (check current docs for the exact timing in your SDK).

**Q1. Expo push token vs FCM/APNs token?**

**A.** Expo token is a wrapper address (`ExponentPushToken[...]`) used with Expo's push service, which forwards to FCM/APNs. With `getDevicePushTokenAsync` you get the raw native token.

**Q2. Where do you send the token?**

**A.** To your backend after login (store per user + device), and refresh it when it changes or on logout (delete it).

**Q3. Local vs remote notification?**

**A.** Local is scheduled on the device (`scheduleNotificationAsync`), no internet needed (reminders). Remote is sent from a server via Expo/FCM/APNs.

**Q4. How to deep-link from a notification tap?**

**A.** Put `data: { screen: 'Orders' }` in the payload; in the response listener read `response.notification.request.content.data` and call `navigation.navigate`.

**Q5. Why is `setNotificationHandler` needed?**

**A.** By default, notifications received while the app is in the foreground are not shown. The handler decides to show banner/sound/badge.

## [300. Full App — Food Delivery UI Clone](../13-interview-problems/300-full-app-food-delivery-ui-clone/notes.md)

**Q. Tricky interview question**

**Q:** Every `ADD` tap re-renders every screen that calls `useCart()`, even `CartScreen` far down the stack. Why, and how do you reduce it?

**A.** The provider's `value` object changes whenever `lines` changes, and every consumer of the context re-renders on a new value (the stack keeps previous screens mounted). Reduce with: split context into two (state and actions; actions are stable), `React.memo` on list rows, or a selector-based store like Zustand/Redux Toolkit where a component subscribes only to the slice it needs. For this small app, `useMemo` on the value is enough.

**Q1. Context vs Redux/Zustand for the cart?**

**A.** Context + useReducer is fine for small state with few updates. For frequent updates and many consumers, Zustand/Redux give selectors and avoid broad re-renders. Both also need persistence (AsyncStorage) if the cart must survive restarts.

**Q2. Why a reducer instead of several `useState`?**

**A.** One pure function describes all transitions, easy to unit test (`cartReducer(state, action)`), and prevents inconsistent updates.

**Q3. How would you replace dummy data with an API?**

**A.** Fetch in Home with `useEffect` (or React Query), keep `loading` / `error` states and `ListEmptyComponent`; the menu is fetched by `id` on the Restaurant screen.

**Q4. How to persist the cart across app restarts?**

**A.** Save `lines` to AsyncStorage on change (`useEffect`) and hydrate in the provider on start (show splash until loaded).

**Q5. What if the user adds from restaurant A, then opens restaurant B?**

**A.** Real apps allow only one restaurant per cart: store `restaurantId` in the cart and on ADD from another restaurant ask "Replace cart?". Our demo allows mixing - mention this as an improvement.
