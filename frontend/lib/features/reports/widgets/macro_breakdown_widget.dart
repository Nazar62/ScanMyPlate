import 'package:flutter/material.dart';
import 'package:fl_chart/fl_chart.dart';
import '../../../core/theme/app_colors.dart';

class MacroBreakdownWidget extends StatelessWidget {
  const MacroBreakdownWidget({super.key});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        SizedBox(
          height: 180,
          width: 180,
          child: PieChart(
            PieChartData(
              sectionsSpace: 0,
              centerSpaceRadius: 40,
              sections: [
                PieChartSectionData(
                  color: AppColors.protein,
                  value: 30,
                  title: '30%',
                  radius: 50,
                  titleStyle: const TextStyle(fontWeight: FontWeight.w900, color: Colors.white, fontSize: 12),
                ),
                PieChartSectionData(
                  color: AppColors.carbs,
                  value: 45,
                  title: '45%',
                  radius: 50,
                  titleStyle: const TextStyle(fontWeight: FontWeight.w900, color: Colors.white, fontSize: 12),
                ),
                PieChartSectionData(
                  color: AppColors.fats,
                  value: 25,
                  title: '25%',
                  radius: 50,
                  titleStyle: const TextStyle(fontWeight: FontWeight.w900, color: Colors.white, fontSize: 12),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(width: 24),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _buildLegendItem('Protein', '30%', AppColors.protein),
              const SizedBox(height: 16),
              _buildLegendItem('Carbs', '45%', AppColors.carbs),
              const SizedBox(height: 16),
              _buildLegendItem('Fats', '25%', AppColors.fats),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildLegendItem(String label, String value, Color color) {
    return Row(
      children: [
        Container(
          width: 12,
          height: 12,
          decoration: BoxDecoration(color: color, shape: BoxShape.circle),
        ),
        const SizedBox(width: 8),
        Text(
          label,
          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14, color: AppColors.textSecondary),
        ),
        const Spacer(),
        Text(
          value,
          style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14, color: AppColors.textPrimary),
        ),
      ],
    );
  }
}
