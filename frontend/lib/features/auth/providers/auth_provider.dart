import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/user_model.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../../../core/constants/api_constants.dart';

final authProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  return AuthNotifier();
});

class AuthState {
  final UserModel? user;
  final String? token;
  final bool isLoading;
  final String? error;

  AuthState({this.user, this.token, this.isLoading = false, this.error});

  AuthState copyWith({UserModel? user, String? token, bool? isLoading, String? error}) {
    return AuthState(
      user: user ?? this.user,
      token: token ?? this.token,
      isLoading: isLoading ?? this.isLoading,
      error: error ?? this.error,
    );
  }
}

class AuthNotifier extends StateNotifier<AuthState> {
  AuthNotifier() : super(AuthState());

  Future<void> login(String email, String password) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final response = await http.post(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.login}'),
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: {'username': email, 'password': password},
      );

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        final token = data['access_token'];
        
        final meResponse = await http.get(
          Uri.parse('${ApiConstants.baseUrl}${ApiConstants.profile}'),
          headers: {'Authorization': 'Bearer $token'},
        );

        if (meResponse.statusCode == 200) {
          final meData = json.decode(meResponse.body);
          final user = UserModel(
            id: meData['id'].toString(),
            email: meData['email'],
            fullName: meData['full_name'] ?? 'User',
            age: meData['age'],
            height: (meData['height'] as num?)?.toDouble(),
            weight: (meData['weight'] as num?)?.toDouble(),
            gender: meData['gender'],
            activityLevel: meData['activity_level'],
            dietaryRestrictions: List<String>.from(meData['dietary_restrictions'] ?? []),
          );
          state = state.copyWith(user: user, token: token, isLoading: false);
        } else {
          state = state.copyWith(isLoading: false, error: 'Failed to fetch user profile');
        }
      } else {
        final errorData = json.decode(response.body);
        String errorMessage = 'Login failed';
        if (errorData['detail'] is String) {
          errorMessage = errorData['detail'];
        } else if (errorData['detail'] is List && errorData['detail'].isNotEmpty) {
          errorMessage = errorData['detail'][0]['msg'] ?? 'Validation Error';
        }
        state = state.copyWith(isLoading: false, error: errorMessage);
      }
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }

  Future<void> signup(String name, String email, String password) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final response = await http.post(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.register}'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'email': email,
          'password': password,
          'full_name': name,
        }),
      );

      if (response.statusCode == 200) {
        // Automatically login the user so they get the access token
        await login(email, password);
      } else {
        final errorData = json.decode(response.body);
        String errorMessage = 'Registration failed';
        if (errorData['detail'] is String) {
          errorMessage = errorData['detail'];
        } else if (errorData['detail'] is List && errorData['detail'].isNotEmpty) {
          errorMessage = errorData['detail'][0]['msg'] ?? 'Validation Error';
        }
        state = state.copyWith(isLoading: false, error: errorMessage);
      }
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }

  Future<void> updateProfile(UserModel updatedUser) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      if (state.token == null) {
        throw Exception('Not authenticated');
      }

      final response = await http.put(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.profile}'),
        headers: {
          'Authorization': 'Bearer ${state.token}',
          'Content-Type': 'application/json',
        },
        body: json.encode({
          'full_name': updatedUser.fullName,
          'age': updatedUser.age,
          'height': updatedUser.height,
          'weight': updatedUser.weight,
          'gender': updatedUser.gender,
          'activity_level': updatedUser.activityLevel,
          'dietary_restrictions': updatedUser.dietaryRestrictions,
        }),
      );

      if (response.statusCode == 200) {
        state = state.copyWith(user: updatedUser, isLoading: false);
      } else {
        final errorData = json.decode(response.body);
        String errorMessage = 'Failed to update profile';
        if (errorData['detail'] is String) {
          errorMessage = errorData['detail'];
        } else if (errorData['detail'] is List && errorData['detail'].isNotEmpty) {
          errorMessage = errorData['detail'][0]['msg'] ?? 'Validation Error';
        }
        state = state.copyWith(isLoading: false, error: errorMessage);
      }
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }

  void logout() {
    state = AuthState();
  }
}
