import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../../core/constants/api_constants.dart';
import '../../auth/providers/auth_provider.dart';
import '../../log_food/models/meal_log_model.dart';

final homeProvider = StateNotifierProvider<HomeNotifier, HomeState>((ref) {
  return HomeNotifier(ref);
});

class HomeState {
  final int consumedCalories;
  final int targetCalories;
  final double protein;
  final double proteinTarget;
  final double carbs;
  final double carbsTarget;
  final double fats;
  final double fatsTarget;
  final bool isLoading;
  final List<MealLog> meals;

  HomeState({
    this.consumedCalories = 0,
    this.targetCalories = 2200,
    this.protein = 0.0,
    this.proteinTarget = 120.0,
    this.carbs = 0.0,
    this.carbsTarget = 250.0,
    this.fats = 0.0,
    this.fatsTarget = 70.0,
    this.isLoading = false,
    this.meals = const [],
  });

  HomeState copyWith({
    int? consumedCalories,
    int? targetCalories,
    double? protein,
    double? proteinTarget,
    double? carbs,
    double? carbsTarget,
    double? fats,
    double? fatsTarget,
    bool? isLoading,
    List<MealLog>? meals,
  }) {
    return HomeState(
      consumedCalories: consumedCalories ?? this.consumedCalories,
      targetCalories: targetCalories ?? this.targetCalories,
      protein: protein ?? this.protein,
      proteinTarget: proteinTarget ?? this.proteinTarget,
      carbs: carbs ?? this.carbs,
      carbsTarget: carbsTarget ?? this.carbsTarget,
      fats: fats ?? this.fats,
      fatsTarget: fatsTarget ?? this.fatsTarget,
      isLoading: isLoading ?? this.isLoading,
      meals: meals ?? this.meals,
    );
  }
}

class HomeNotifier extends StateNotifier<HomeState> {
  final Ref ref;
  
  HomeNotifier(this.ref) : super(HomeState());

  Future<void> refresh() async {
    state = state.copyWith(isLoading: true);
    try {
      final token = ref.read(authProvider).token;
      if (token == null) {
        state = state.copyWith(isLoading: false);
        return;
      }

      final response = await http.get(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.dailyReport}'),
        headers: {'Authorization': 'Bearer $token'},
      );

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        final totals = data['totals'] ?? {};
        final List<dynamic> mealsList = data['meals'] ?? [];
        
        state = state.copyWith(
          isLoading: false,
          consumedCalories: (totals['calories'] ?? 0).toInt(),
          protein: (totals['protein'] ?? 0).toDouble(),
          carbs: (totals['carbs'] ?? 0).toDouble(),
          fats: (totals['fats'] ?? 0).toDouble(),
          meals: mealsList.map((m) => MealLog.fromJson(m)).toList(),
        );
      } else {
        state = state.copyWith(isLoading: false);
      }
    } catch (e) {
      state = state.copyWith(isLoading: false);
    }
  }
}
