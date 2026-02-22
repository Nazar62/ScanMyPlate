import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';
import '../widgets/nutrition_chart_widget.dart';
import '../widgets/macro_breakdown_widget.dart';
import '../../home/widgets/daily_tip_card.dart';

class DailyReportScreen extends StatelessWidget {
  const DailyReportScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Nutrition Report', style: TextStyle(fontWeight: FontWeight.w800)),
        centerTitle: true,
        actions: [
          IconButton(
            icon: const Icon(Icons.ios_share_rounded, color: AppColors.textPrimary),
            onPressed: () {},
          ),
          const SizedBox(width: 8),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.symmetric(vertical: 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _buildDatePicker(context),
            const SizedBox(height: 32),
            _buildChartSection(context),
            const SizedBox(height: 40),
            _buildMacroSection(context),
            const SizedBox(height: 40),
            _buildMicroSection(context),
            const SizedBox(height: 40),
            _buildInsightSection(context),
            const SizedBox(height: 24),
          ],
        ),
      ),
    );
  }

  Widget _buildDatePicker(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          IconButton(
            icon: const Icon(Icons.chevron_left_rounded, color: AppColors.textPrimary),
            onPressed: () {},
          ),
          const SizedBox(width: 16),
          Row(
            children: const [
              Text(
                'Today, Oct 24',
                style: TextStyle(
                  fontWeight: FontWeight.w900,
                  fontSize: 20,
                  color: AppColors.textPrimary,
                ),
              ),
              SizedBox(width: 8),
              Icon(Icons.calendar_month_rounded, color: AppColors.primary, size: 20),
            ],
          ),
          const SizedBox(width: 16),
          IconButton(
            icon: const Icon(Icons.chevron_right_rounded, color: AppColors.textPrimary),
            onPressed: () {},
          ),
        ],
      ),
    );
  }

  Widget _buildChartSection(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Container(
        padding: const EdgeInsets.all(24),
        decoration: BoxDecoration(
          color: AppColors.primary.withOpacity(0.05),
          borderRadius: BorderRadius.circular(32),
        ),
        child: Row(
          children: [
            const Expanded(
              flex: 1,
              child: NutritionChartWidget(percentage: 0.84, value: '1,840'),
            ),
            const SizedBox(width: 24),
            Expanded(
              flex: 1,
              child: _buildMealSummaryList(context),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildMealSummaryList(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildMealSummaryItem('Breakfast', '420 kcal', Icons.egg_alt_rounded),
        const SizedBox(height: 12),
        _buildMealSummaryItem('Lunch', '680 kcal', Icons.lunch_dining_rounded),
        const SizedBox(height: 12),
        _buildMealSummaryItem('Dinner', '540 kcal', Icons.dinner_dining_rounded),
        const SizedBox(height: 12),
        _buildMealSummaryItem('Snacks', '200 kcal', Icons.cookie_rounded),
      ],
    );
  }

  Widget _buildMealSummaryItem(String label, String value, IconData icon) {
    return Row(
      children: [
        Icon(icon, size: 16, color: AppColors.textMuted),
        const SizedBox(width: 8),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                label,
                style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 12, color: AppColors.textPrimary),
              ),
              Text(
                value,
                style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 10, color: AppColors.textMuted),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildMacroSection(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Macronutrients',
            style: TextStyle(fontWeight: FontWeight.w900, fontSize: 20),
          ),
          const SizedBox(height: 24),
          const MacroBreakdownWidget(),
        ],
      ),
    );
  }

  Widget _buildMicroSection(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Micronutrients',
            style: TextStyle(fontWeight: FontWeight.w900, fontSize: 20),
          ),
          const SizedBox(height: 24),
          _buildMicroBar('Vitamin A', 0.8),
          const SizedBox(height: 16),
          _buildMicroBar('Vitamin C', 1.0),
          const SizedBox(height: 16),
          _buildMicroBar('Vitamin D', 0.4),
          const SizedBox(height: 16),
          _buildMicroBar('Calcium', 0.6),
        ],
      ),
    );
  }

  Widget _buildMicroBar(String label, double percentage) {
    return Column(
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(label, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
            Text('${(percentage * 100).toInt()}%', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 14, color: percentage >= 1.0 ? AppColors.primary : AppColors.textSecondary)),
          ],
        ),
        const SizedBox(height: 8),
        ClipRRect(
          borderRadius: BorderRadius.circular(5),
          child: LinearProgressIndicator(
            value: percentage,
            backgroundColor: AppColors.border.withOpacity(0.5),
            color: percentage >= 1.0 ? AppColors.primary : AppColors.success.withOpacity(0.6),
            minHeight: 8,
          ),
        ),
      ],
    );
  }

  Widget _buildInsightSection(BuildContext context) {
    return const Padding(
      padding: EdgeInsets.symmetric(horizontal: 24),
      child: DailyTipCard(tip: 'You are slightly low on Fiber today; consider adding beans or berries to your next meal.'),
    );
  }
}
