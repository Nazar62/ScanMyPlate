import 'food_item_model.dart';

class MealLog {
  final String id;
  final String userId;
  final FoodItem foodItem;
  final String mealType; // Breakfast, Lunch, Dinner, Snack
  final double quantity;
  final DateTime consumedAt;

  MealLog({
    required this.id,
    required this.userId,
    required this.foodItem,
    required this.mealType,
    required this.quantity,
    required this.consumedAt,
  });

  factory MealLog.fromJson(Map<String, dynamic> json) {
    return MealLog(
      id: json['id'].toString(),
      userId: json['user_id'].toString(),
      foodItem: FoodItem.fromJson(json['food_item']),
      mealType: json['meal_type'],
      quantity: (json['quantity'] as num).toDouble(),
      consumedAt: DateTime.parse(json['consumed_at']),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'userId': userId,
      'foodItem': foodItem.toJson(),
      'mealType': mealType,
      'quantity': quantity,
      'consumedAt': consumedAt.toIso8601String(),
    };
  }
}
