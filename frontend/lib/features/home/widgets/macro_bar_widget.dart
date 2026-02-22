import 'package:flutter/material.dart';
import 'package:percent_indicator/linear_percent_indicator.dart';
import '../../../core/theme/app_colors.dart';

class MacroBarWidget extends StatelessWidget {
  final String label;
  final double current;
  final double target;
  final Color color;

  const MacroBarWidget({
    super.key,
    required this.label,
    required this.current,
    required this.target,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    final percentage = (current / target).clamp(0.0, 1.0);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              label,
              style: const TextStyle(
                fontWeight: FontWeight.w800,
                fontSize: 14,
                color: AppColors.textPrimary,
              ),
            ),
            Text(
              '${current.toInt()}g / ${target.toInt()}g',
              style: TextStyle(
                fontWeight: FontWeight.w700,
                fontSize: 12,
                color: color,
              ),
            ),
          ],
        ),
        const SizedBox(height: 8),
        LinearPercentIndicator(
          padding: EdgeInsets.zero,
          lineHeight: 10.0,
          percent: percentage,
          backgroundColor: color.withOpacity(0.1),
          progressColor: color,
          barRadius: const Radius.circular(5),
          animation: true,
          animationDuration: 1000,
        ),
      ],
    );
  }
}
