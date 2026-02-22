import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../../core/constants/api_constants.dart';
import '../../auth/providers/auth_provider.dart';

final reportsProvider = StateNotifierProvider<ReportsNotifier, ReportsState>((ref) {
  return ReportsNotifier(ref);
});

class ReportsState {
  final DateTime selectedDate;
  final bool isLoading;
  final Map<String, dynamic> dailyStats;

  ReportsState({
    required this.selectedDate,
    this.isLoading = false,
    this.dailyStats = const {},
  });

  ReportsState copyWith({
    DateTime? selectedDate,
    bool? isLoading,
    Map<String, dynamic>? dailyStats,
  }) {
    return ReportsState(
      selectedDate: selectedDate ?? this.selectedDate,
      isLoading: isLoading ?? this.isLoading,
      dailyStats: dailyStats ?? this.dailyStats,
    );
  }
}

class ReportsNotifier extends StateNotifier<ReportsState> {
  final Ref ref;

  ReportsNotifier(this.ref) : super(ReportsState(selectedDate: DateTime.now()));

  Future<void> setDate(DateTime date) async {
    state = state.copyWith(selectedDate: date, isLoading: true);
    try {
      final token = ref.read(authProvider).token;
      if (token == null) {
        state = state.copyWith(isLoading: false);
        return;
      }

      final dateString = "${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}";
      final response = await http.get(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.dailyReport}?target_date=$dateString'),
        headers: {'Authorization': 'Bearer $token'},
      );

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        state = state.copyWith(
          isLoading: false,
          dailyStats: data,
        );
      } else {
        state = state.copyWith(isLoading: false, dailyStats: {});
      }
    } catch (e) {
      state = state.copyWith(isLoading: false, dailyStats: {});
    }
  }
}
