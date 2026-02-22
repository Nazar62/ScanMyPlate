import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../models/food_item_model.dart';
import '../../../core/constants/api_constants.dart';
import '../../auth/providers/auth_provider.dart';


final logFoodProvider = StateNotifierProvider<LogFoodNotifier, LogFoodState>((ref) {
  return LogFoodNotifier(ref);
});

class LogFoodState {
  final FoodItem? scannedItem;
  final List<FoodItem> searchResults;
  final bool isScanning;
  final bool isLoading;
  final String? error;

  LogFoodState({
    this.scannedItem,
    this.searchResults = const [],
    this.isScanning = false,
    this.isLoading = false,
    this.error,
  });

  LogFoodState copyWith({
    FoodItem? scannedItem,
    List<FoodItem>? searchResults,
    bool? isScanning,
    bool? isLoading,
    String? error,
  }) {
    return LogFoodState(
      scannedItem: scannedItem ?? this.scannedItem,
      searchResults: searchResults ?? this.searchResults,
      isScanning: isScanning ?? this.isScanning,
      isLoading: isLoading ?? this.isLoading,
      error: error ?? this.error,
    );
  }
}

class LogFoodNotifier extends StateNotifier<LogFoodState> {
  final Ref ref;

  LogFoodNotifier(this.ref) : super(LogFoodState());

  Future<void> scanPhoto(String imagePath) async {
    state = state.copyWith(isScanning: true, error: null);
    try {
      final token = ref.read(authProvider).token;
      if (token == null) throw Exception('Not authenticated');

      var request = http.MultipartRequest(
        'POST', 
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.analyzePhoto}')
      );
      request.headers['Authorization'] = 'Bearer $token';
      request.files.add(await http.MultipartFile.fromPath('file', imagePath));

      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        final foods = data['foods'] as List;
        
        if (foods.isNotEmpty) {
          final firstFood = foods.first;
          final item = FoodItem(
            id: '', // Empty because it's not saved to DB yet
            name: firstFood['name'] ?? 'Unknown',
            calories: (firstFood['calories'] ?? 0).toInt(),
            protein: (firstFood['protein_g'] ?? 0).toDouble(),
            carbs: (firstFood['carbs_g'] ?? 0).toDouble(),
            fats: (firstFood['fat_g'] ?? 0).toDouble(),
            servingSize: "${firstFood['estimated_grams'] ?? 100}g",
          );
          state = state.copyWith(scannedItem: item, isScanning: false);
        } else {
          state = state.copyWith(isScanning: false, error: 'No food detected');
        }
      } else {
        final errorData = json.decode(response.body);
        state = state.copyWith(isScanning: false, error: errorData['detail'] ?? 'Analysis failed');
      }
    } catch (e) {
      state = state.copyWith(isScanning: false, error: e.toString());
    }
  }

  Future<void> scanBarcode(String code) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final token = ref.read(authProvider).token;
      if (token == null) throw Exception('Not authenticated');

      final response = await http.get(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.barcodeLookup}$code'),
        headers: {'Authorization': 'Bearer $token'},
      );

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        final item = FoodItem(
          id: '', // Will be assigned on save
          name: data['name'] ?? 'Unknown Product',
          brand: data['brand'] ?? 'Unknown Brand',
          calories: (data['calories'] ?? 0).toInt(),
          protein: (data['protein'] ?? 0).toDouble(),
          carbs: (data['carbs'] ?? 0).toDouble(),
          fats: (data['fats'] ?? 0).toDouble(),
          servingSize: data['serving_size'] ?? '100g',
        );
        state = state.copyWith(scannedItem: item, isLoading: false);
      } else {
        final errorData = json.decode(response.body);
        state = state.copyWith(isLoading: false, error: errorData['detail'] ?? 'Barcode lookup failed');
      }
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }

  Future<void> logMeal(FoodItem item, String mealType, double quantity) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final token = ref.read(authProvider).token;
      if (token == null) throw Exception('Not authenticated');

      // 1. Save food to DB or get ID
      final foodResponse = await http.post(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.foodCreate}'),
        headers: {
          'Authorization': 'Bearer $token',
          'Content-Type': 'application/json',
        },
        body: json.encode({
          'name': item.name,
          'brand': item.brand,
          'calories': item.calories,
          'protein': item.protein,
          'carbs': item.carbs,
          'fats': item.fats,
          'serving_size': item.servingSize,
        }),
      );

      if (foodResponse.statusCode != 200) {
        throw Exception('Failed to save food to database');
      }

      final foodData = json.decode(foodResponse.body);
      final int foodItemId = foodData['id'];

      // 2. Log Meal
      final logResponse = await http.post(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.logMeal}'),
        headers: {
          'Authorization': 'Bearer $token',
          'Content-Type': 'application/json',
        },
        body: json.encode({
          'food_item_id': foodItemId,
          'meal_type': mealType,
          'quantity': quantity,
        }),
      );

      if (logResponse.statusCode == 200) {
        state = state.copyWith(scannedItem: null, isLoading: false, isScanning: false);
      } else {
        final errorData = json.decode(logResponse.body);
        state = state.copyWith(isLoading: false, error: errorData['detail'] ?? 'Failed to log meal');
      }
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }
}
