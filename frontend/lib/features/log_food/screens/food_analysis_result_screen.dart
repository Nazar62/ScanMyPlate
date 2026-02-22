import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/widgets/custom_button.dart';
import '../../home/widgets/macro_bar_widget.dart';

class FoodAnalysisResultScreen extends StatelessWidget {
  const FoodAnalysisResultScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Analysis Result', style: TextStyle(fontWeight: FontWeight.w800)),
        centerTitle: true,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildFoodHeader(context),
            const SizedBox(height: 32),
            _buildNutritionSummary(context),
            const SizedBox(height: 32),
            const Text(
              'Detailed Breakdown',
              style: TextStyle(fontWeight: FontWeight.w900, fontSize: 18),
            ),
            const SizedBox(height: 16),
            _buildDetailedBreakdown(context),
            const SizedBox(height: 48),
            CustomButton(
              text: 'Add to Breakfast',
              onPressed: () => Navigator.pop(context),
            ),
            const SizedBox(height: 16),
            CustomButton(
              text: 'Adjust Portion',
              isSecondary: true,
              onPressed: () {},
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFoodHeader(BuildContext context) {
    return Row(
      children: [
        Container(
          width: 80,
          height: 80,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(20),
            image: const DecorationImage(
              image: NetworkImage('https://images.unsplash.com/photo-1546069901-ba9599a7e63c?ixlib=rb-4.0.3&auto=format&fit=crop&w=200&q=80'),
              fit: BoxFit.cover,
            ),
          ),
        ),
        const SizedBox(width: 16),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Healthy Garden Salad',
                style: TextStyle(fontWeight: FontWeight.w900, fontSize: 22),
              ),
              const SizedBox(height: 4),
              Row(
                children: [
                  const Icon(Icons.restaurant_menu_rounded, size: 14, color: AppColors.textMuted),
                  const SizedBox(width: 4),
                  Text(
                    '1 serving (250g)',
                    style: TextStyle(color: AppColors.textMuted, fontWeight: FontWeight.w600),
                  ),
                ],
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildNutritionSummary(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        color: AppColors.primary.withOpacity(0.05),
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: AppColors.primary.withOpacity(0.1)),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _buildNutrientStat('Calories', '320', 'kcal', AppColors.primary),
          _buildVerticalDivider(),
          _buildNutrientStat('Protein', '12', 'g', AppColors.protein),
          _buildVerticalDivider(),
          _buildNutrientStat('Carbs', '42', 'g', AppColors.carbs),
        ],
      ),
    );
  }

  Widget _buildNutrientStat(String label, String value, String unit, Color color) {
    return Column(
      children: [
        Text(
          label,
          style: const TextStyle(fontSize: 10, fontWeight: FontWeight.w800, color: AppColors.textMuted),
        ),
        const SizedBox(height: 4),
        RichText(
          text: TextSpan(
            children: [
              TextSpan(
                text: value,
                style: TextStyle(fontSize: 20, fontWeight: FontWeight.w900, color: color),
              ),
              TextSpan(
                text: ' $unit',
                style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: color.withOpacity(0.8)),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildVerticalDivider() {
    return Container(height: 40, width: 1, color: AppColors.border);
  }

  Widget _buildDetailedBreakdown(BuildContext context) {
    return Column(
      children: [
        const MacroBarWidget(label: 'Protein', current: 12, target: 12, color: AppColors.protein),
        const SizedBox(height: 16),
        const MacroBarWidget(label: 'Carbs', current: 42, target: 42, color: AppColors.carbs),
        const SizedBox(height: 16),
        const MacroBarWidget(label: 'Fats', current: 8, target: 8, color: AppColors.fats),
      ],
    );
  }
}
