import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'features/auth/screens/splash_screen.dart';
import 'features/auth/screens/onboarding_screen.dart';
import 'features/auth/screens/login_screen.dart';
import 'features/auth/screens/signup_screen.dart';
import 'features/auth/screens/forgot_password_screen.dart';
import 'features/auth/screens/profile_setup_screen.dart';
import 'features/home/screens/home_screen.dart';
import 'features/log_food/screens/photo_scan_screen.dart';
import 'features/reports/screens/daily_report_screen.dart';
import 'features/auth/providers/auth_provider.dart';
import 'features/chat/screens/chat_screen.dart';
import 'features/history/screens/history_screen.dart';
import 'features/profile/screens/profile_screen.dart';
import 'core/widgets/bottom_nav_bar.dart';

final GlobalKey<NavigatorState> _rootNavigatorKey = GlobalKey<NavigatorState>();
final GlobalKey<NavigatorState> _shellNavigatorKey = GlobalKey<NavigatorState>();

final routerProvider = Provider<GoRouter>((ref) {
  final authState = ref.watch(authProvider);

  return GoRouter(
    navigatorKey: _rootNavigatorKey,
    initialLocation: '/splash',
    redirect: (context, state) {
      final isCreatingAccount = state.matchedLocation == '/signup' || 
                                state.matchedLocation == '/login' ||
                                state.matchedLocation == '/splash' ||
                                state.matchedLocation == '/onboarding' ||
                                state.matchedLocation == '/forgot-password';

      // If user is authenticated
      if (authState.user != null) {
        // You can customize the condition here. For example, if a backend adds
        // a boolean `isProfileComplete` flag. For now, we assume if they hit
        // an unprotected route while logged in, they go to home.
        // We check if the user is missing basic health metrics like age or weight
        final needsSetup = authState.user!.age == null || authState.user!.weight == null;
        
        if (needsSetup && state.matchedLocation != '/profile-setup') {
           return '/profile-setup';
        }

        if (isCreatingAccount && !needsSetup) {
          return '/home';
        }
      } else {
        // If user is NOT authenticated, but trying to access protected routes
        if (!isCreatingAccount) {
          return '/login';
        }
      }
      return null;
    },
    routes: [
      GoRoute(path: '/splash', builder: (context, state) => const SplashScreen()),
      GoRoute(path: '/onboarding', builder: (context, state) => const OnboardingScreen()),
      GoRoute(path: '/login', builder: (context, state) => const LoginScreen()),
      GoRoute(path: '/signup', builder: (context, state) => const SignupScreen()),
      GoRoute(path: '/forgot-password', builder: (context, state) => const ForgotPasswordScreen()),
      GoRoute(path: '/profile-setup', builder: (context, state) => const ProfileSetupScreen()),
      
      // Main Application with Bottom Navigation
      ShellRoute(
        navigatorKey: _shellNavigatorKey,
        builder: (context, state, child) {
          return Scaffold(
            body: child,
            bottomNavigationBar: BottomNavBar(
              currentIndex: _calculateSelectedIndex(state.uri.toString()),
              onTap: (index) => _onItemTapped(index, context),
            ),
          );
        },
        routes: [
          GoRoute(path: '/home', builder: (context, state) => const HomeScreen()),
          GoRoute(path: '/scan', builder: (context, state) => const PhotoScanScreen()),
          GoRoute(path: '/chat', builder: (context, state) => const ChatScreen()),
          GoRoute(path: '/report', builder: (context, state) => const DailyReportScreen()),
          GoRoute(path: '/history', builder: (context, state) => const HistoryScreen()),
          GoRoute(path: '/profile', builder: (context, state) => const ProfileScreen()),
        ],
      ),
    ],
  );
});

int _calculateSelectedIndex(String location) {
  if (location.startsWith('/home')) return 0;
  if (location.startsWith('/scan')) return 1;
  if (location.startsWith('/chat')) return 2;
  if (location.startsWith('/history')) return 3;
  if (location.startsWith('/profile')) return 4;
  return 0;
}

void _onItemTapped(int index, BuildContext context) {
  switch (index) {
    case 0: context.go('/home'); break;
    case 1: context.go('/scan'); break;
    case 2: context.go('/chat'); break;
    case 3: context.go('/history'); break;
    case 4: context.go('/profile'); break;
  }
}
