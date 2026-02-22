import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/theme/app_colors.dart';
import '../widgets/calorie_ring_widget.dart';
import '../widgets/macro_bar_widget.dart';
import '../widgets/meal_card_widget.dart';
import 'package:intl/intl.dart';
import '../../log_food/models/meal_log_model.dart';
import '../providers/home_provider.dart';
import '../../auth/providers/auth_provider.dart';

class HomeScreen extends ConsumerStatefulWidget {
  const HomeScreen({super.key});

  @override
  ConsumerState<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends ConsumerState<HomeScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => ref.read(homeProvider.notifier).refresh());
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(vertical: 24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _buildHeader(context, ref),
              const SizedBox(height: 32),
              _buildCalorieSection(context, ref),
              const SizedBox(height: 32),
              _buildMacroSection(context, ref),
              const SizedBox(height: 40),
              _buildMealSection(context, ref),
              const SizedBox(height: 32),
              _buildDailyTip(context),
              const SizedBox(height: 24),
            ],
          ),
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {}, // Navigate to scan
        backgroundColor: AppColors.primary,
        child: const Icon(Icons.add_rounded, color: Colors.white, size: 32),
      ),
    );
  }

  Widget _buildHeader(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authProvider).user;
    final firstName = user?.fullName.split(' ').first ?? 'User';

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Thursday, Oct 24',
                style: Theme.of(context).textTheme.labelLarge?.copyWith(
                  color: AppColors.textMuted,
                  letterSpacing: 1.1,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'Hello, $firstName! 👋',
                style: Theme.of(context).textTheme.displayLarge?.copyWith(
                  fontSize: 28,
                  fontWeight: FontWeight.w900,
                ),
              ),
            ],
          ),
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: Colors.white,
              shape: BoxShape.circle,
              border: Border.all(color: AppColors.border),
            ),
            child: const Icon(Icons.notifications_none_rounded, color: AppColors.textPrimary),
          ),
        ],
      ),
    );
  }

  Widget _buildCalorieSection(BuildContext context, WidgetRef ref) {
    final homeState = ref.watch(homeProvider);
    final remaining = (homeState.targetCalories - homeState.consumedCalories).clamp(0, double.infinity).toInt();

    return Center(
      child: Column(
        children: [
          CalorieRingWidget(consumed: homeState.consumedCalories, total: homeState.targetCalories),
          const SizedBox(height: 24),
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              _buildSimpleStat('REMAINING', '$remaining', Colors.orange),
              const SizedBox(width: 48),
              _buildSimpleStat('BURNED', '0', AppColors.primary), // Need burned feature
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildSimpleStat(String label, String value, Color color) {
    return Column(
      children: [
        Text(
          label,
          style: const TextStyle(
            fontSize: 10,
            fontWeight: FontWeight.w800,
            color: AppColors.textMuted,
            letterSpacing: 1.2,
          ),
        ),
        const SizedBox(height: 4),
        Text(
          value,
          style: TextStyle(
            fontSize: 18,
            fontWeight: FontWeight.w900,
            color: color,
          ),
        ),
      ],
    );
  }

  Widget _buildMacroSection(BuildContext context, WidgetRef ref) {
    final homeState = ref.watch(homeProvider);

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Column(
        children: [
          MacroBarWidget(
            label: 'Protein',
            current: homeState.protein,
            target: homeState.proteinTarget,
            color: AppColors.protein,
          ),
          const SizedBox(height: 16),
          MacroBarWidget(
            label: 'Carbs',
            current: homeState.carbs,
            target: homeState.carbsTarget,
            color: AppColors.carbs,
          ),
          const SizedBox(height: 16),
          MacroBarWidget(
            label: 'Fats',
            current: homeState.fats,
            target: homeState.fatsTarget,
            color: AppColors.fats,
          ),
        ],
      ),
    );
  }

  Widget _buildMealSection(BuildContext context, WidgetRef ref) {
    final homeState = ref.watch(homeProvider);
    final meals = homeState.meals;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Padding(
          padding: EdgeInsets.symmetric(horizontal: 24),
          child: Text(
            'Today\'s Meals',
            style: TextStyle(
              fontWeight: FontWeight.w900,
              fontSize: 20,
              color: AppColors.textPrimary,
            ),
          ),
        ),
        const SizedBox(height: 16),
        if (meals.isEmpty)
          const Padding(
            padding: EdgeInsets.symmetric(horizontal: 24),
            child: Text(
              'No meals logged yet today.',
              style: TextStyle(color: AppColors.textSecondary),
            ),
          )
        else
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 24),
            child: Row(
              children: meals.map((meal) {
                return MealCardWidget(
                  title: meal.mealType,
                  time: DateFormat.jm().format(meal.consumedAt.toLocal()),
                  calories: (meal.foodItem.calories * meal.quantity).toInt(),
                  icon: _getIconForMealType(meal.mealType),
                );
              }).toList(),
            ),
          ),
      ],
    );
  }

  IconData _getIconForMealType(String type) {
    switch (type.toLowerCase()) {
      case 'breakfast':
        return Icons.egg_alt_rounded;
      case 'lunch':
        return Icons.lunch_dining_rounded;
      case 'dinner':
        return Icons.dinner_dining_rounded;
      case 'snack':
      default:
        return Icons.cookie_rounded;
    }
  }

  Widget _buildDailyTip(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Container(
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          color: AppColors.primary.withOpacity(0.05),
          borderRadius: BorderRadius.circular(24),
          border: Border.all(color: AppColors.primary.withOpacity(0.1)),
        ),
        child: Row(
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: const BoxDecoration(
                color: AppColors.primary,
                shape: BoxShape.circle,
              ),
              child: const Icon(Icons.lightbulb_outline_rounded, color: Colors.white, size: 24),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Daily Health Tip',
                    style: TextStyle(
                      fontWeight: FontWeight.w900,
                      fontSize: 14,
                      color: AppColors.primary,
                    ),
                  ),
                  const SizedBox(height: 4),
                  const Text(
                    'Drinking water before meals can help with weight management.',
                    style: TextStyle(
                      fontWeight: FontWeight.w600,
                      fontSize: 14,
                      color: AppColors.textPrimary,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
