import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;
import 'package:intl/intl.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/constants/api_constants.dart';
import '../../auth/providers/auth_provider.dart';

class HistoryScreen extends ConsumerStatefulWidget {
  const HistoryScreen({super.key});

  @override
  ConsumerState<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends ConsumerState<HistoryScreen> {
  List<dynamic> _meals = [];
  bool _isLoading = true;
  String? _error;
  DateTime _selectedDate = DateTime.now();

  @override
  void initState() {
    super.initState();
    _loadMeals();
  }

  String? get _token => ref.read(authProvider).token;

  Future<void> _loadMeals() async {
    if (_token == null) return;
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final dateStr = DateFormat('yyyy-MM-dd').format(_selectedDate);
      final response = await http.get(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.dailyReport}?target_date=$dateStr'),
        headers: {'Authorization': 'Bearer $_token'},
      );

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        setState(() {
          _meals = data['meals'] ?? [];
          _isLoading = false;
        });
      } else {
        setState(() {
          _error = 'Failed to load history.';
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  void _changeDate(int days) {
    setState(() {
      _selectedDate = _selectedDate.add(Duration(days: days));
    });
    _loadMeals();
  }

  Future<void> _pickDate() async {
    final picked = await showDatePicker(
      context: context,
      initialDate: _selectedDate,
      firstDate: DateTime(2024),
      lastDate: DateTime.now(),
      builder: (context, child) => Theme(
        data: Theme.of(context).copyWith(
          colorScheme: const ColorScheme.light(primary: AppColors.primary),
        ),
        child: child!,
      ),
    );
    if (picked != null) {
      setState(() => _selectedDate = picked);
      _loadMeals();
    }
  }

  // ── REPORT GENERATION ──
  void _showReportMenu() {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (ctx) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Generate Report',
                style: TextStyle(fontWeight: FontWeight.w900, fontSize: 20, color: AppColors.textPrimary),
              ),
              const SizedBox(height: 4),
              const Text(
                'Choose the time period for your nutrition report',
                style: TextStyle(color: AppColors.textSecondary, fontSize: 13),
              ),
              const SizedBox(height: 16),
              _reportOption(ctx, Icons.today_rounded, 'Daily Report', 'Detailed breakdown for a single day', 'daily'),
              const SizedBox(height: 10),
              _reportOption(ctx, Icons.date_range_rounded, 'Weekly Report', 'Overview of your week\'s nutrition', 'weekly'),
              const SizedBox(height: 10),
              _reportOption(ctx, Icons.calendar_month_rounded, 'Monthly Report', 'Full month nutrition summary', 'monthly'),
            ],
          ),
        ),
      ),
    );
  }

  Widget _reportOption(BuildContext ctx, IconData icon, String title, String subtitle, String type) {
    return InkWell(
      onTap: () {
        Navigator.pop(ctx);
        _generateReport(type);
      },
      borderRadius: BorderRadius.circular(16),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: const Color(0xFFF1F5F9),
          borderRadius: BorderRadius.circular(16),
        ),
        child: Row(
          children: [
            Container(
              width: 48,
              height: 48,
              decoration: BoxDecoration(
                color: AppColors.primary.withOpacity(0.1),
                borderRadius: BorderRadius.circular(14),
              ),
              child: Icon(icon, color: AppColors.primary, size: 24),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(title, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15)),
                  Text(subtitle, style: const TextStyle(color: AppColors.textMuted, fontSize: 12)),
                ],
              ),
            ),
            const Icon(Icons.chevron_right_rounded, color: AppColors.textMuted),
          ],
        ),
      ),
    );
  }

  Future<void> _generateReport(String type) async {
    if (_token == null) return;

    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (_) => const Center(child: CircularProgressIndicator(color: AppColors.primary)),
    );

    try {
      String url;
      switch (type) {
        case 'daily':
          final dateStr = DateFormat('yyyy-MM-dd').format(_selectedDate);
          url = '${ApiConstants.baseUrl}${ApiConstants.dailyReport}?target_date=$dateStr';
          break;
        case 'weekly':
          final dateStr = DateFormat('yyyy-MM-dd').format(_selectedDate);
          url = '${ApiConstants.baseUrl}${ApiConstants.weeklyReport}?target_date=$dateStr';
          break;
        case 'monthly':
          url = '${ApiConstants.baseUrl}${ApiConstants.monthlyReport}?year=${_selectedDate.year}&month=${_selectedDate.month}';
          break;
        default:
          url = '${ApiConstants.baseUrl}${ApiConstants.dailyReport}';
      }

      final response = await http.get(
        Uri.parse(url),
        headers: {'Authorization': 'Bearer $_token'},
      );

      if (!mounted) return;
      Navigator.pop(context); // Close loading dialog

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        _showReportDialog(type, data);
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Failed to generate report.'), backgroundColor: Colors.red),
        );
      }
    } catch (e) {
      if (mounted) {
        Navigator.pop(context);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
        );
      }
    }
  }

  void _showReportDialog(String type, Map<String, dynamic> data) {
    showDialog(
      context: context,
      builder: (ctx) => Dialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
        child: SingleChildScrollView(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Container(
                      width: 44,
                      height: 44,
                      decoration: BoxDecoration(
                        color: AppColors.primary.withOpacity(0.1),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: const Icon(Icons.analytics_rounded, color: AppColors.primary),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Text(
                        '${type[0].toUpperCase()}${type.substring(1)} Report',
                        style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 18),
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.close_rounded, size: 20),
                      onPressed: () => Navigator.pop(ctx),
                    ),
                  ],
                ),
                const Divider(height: 32),
                if (type == 'daily') ..._buildDailyReport(data),
                if (type == 'weekly') ..._buildWeeklyReport(data),
                if (type == 'monthly') ..._buildMonthlyReport(data),
              ],
            ),
          ),
        ),
      ),
    );
  }

  List<Widget> _buildDailyReport(Map<String, dynamic> data) {
    final totals = data['totals'] ?? {};
    final meals = data['meals'] as List? ?? [];
    return [
      Text('Date: ${data['date']}', style: const TextStyle(color: AppColors.textSecondary, fontSize: 13)),
      const SizedBox(height: 16),
      _reportStatRow('Calories', '${(totals['calories'] ?? 0).toInt()} kcal'),
      _reportStatRow('Protein', '${(totals['protein'] ?? 0).toStringAsFixed(1)}g'),
      _reportStatRow('Carbs', '${(totals['carbs'] ?? 0).toStringAsFixed(1)}g'),
      _reportStatRow('Fats', '${(totals['fats'] ?? 0).toStringAsFixed(1)}g'),
      _reportStatRow('Fiber', '${(totals['fiber'] ?? 0).toStringAsFixed(1)}g'),
      const SizedBox(height: 12),
      Text('${meals.length} meal(s) logged', style: const TextStyle(color: AppColors.textMuted, fontSize: 13)),
    ];
  }

  List<Widget> _buildWeeklyReport(Map<String, dynamic> data) {
    final averages = data['averages'] ?? {};
    final insights = data['insights'] as List? ?? [];
    return [
      Text('${data['start_date']} → ${data['end_date']}', style: const TextStyle(color: AppColors.textSecondary, fontSize: 13)),
      const SizedBox(height: 12),
      const Text('Daily Averages', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 14)),
      const SizedBox(height: 8),
      _reportStatRow('Avg Calories', '${(averages['calories'] ?? 0).toInt()} kcal'),
      _reportStatRow('Avg Protein', '${(averages['protein'] ?? 0).toStringAsFixed(1)}g'),
      _reportStatRow('Avg Carbs', '${(averages['carbs'] ?? 0).toStringAsFixed(1)}g'),
      _reportStatRow('Avg Fats', '${(averages['fats'] ?? 0).toStringAsFixed(1)}g'),
      if (insights.isNotEmpty) ...[
        const SizedBox(height: 16),
        const Text('Insights', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 14)),
        const SizedBox(height: 8),
        ...insights.map((i) => Padding(
          padding: const EdgeInsets.only(bottom: 6),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('💡 ', style: TextStyle(fontSize: 14)),
              Expanded(child: Text(i, style: const TextStyle(fontSize: 13, color: AppColors.textSecondary))),
            ],
          ),
        )),
      ],
    ];
  }

  List<Widget> _buildMonthlyReport(Map<String, dynamic> data) {
    final summary = data['summary'] ?? {};
    return [
      Text('Month: ${data['month']}', style: const TextStyle(color: AppColors.textSecondary, fontSize: 13)),
      const SizedBox(height: 12),
      _reportStatRow('Total Meals', '${data['total_logs'] ?? 0}'),
      _reportStatRow('Total Calories', '${(summary['calories'] ?? 0).toInt()} kcal'),
      _reportStatRow('Total Protein', '${(summary['protein'] ?? 0).toStringAsFixed(1)}g'),
      _reportStatRow('Total Carbs', '${(summary['carbs'] ?? 0).toStringAsFixed(1)}g'),
      _reportStatRow('Total Fats', '${(summary['fats'] ?? 0).toStringAsFixed(1)}g'),
    ];
  }

  Widget _reportStatRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(color: AppColors.textSecondary, fontSize: 14)),
          Text(value, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14, color: AppColors.textPrimary)),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isToday = DateUtils.isSameDay(_selectedDate, DateTime.now());
    final dateLabel = isToday
        ? 'Today, ${DateFormat('MMM d').format(_selectedDate)}'
        : DateFormat('EEE, MMM d').format(_selectedDate);

    return Scaffold(
      appBar: AppBar(
        title: const Text('History', style: TextStyle(fontWeight: FontWeight.w900)),
        centerTitle: true,
        actions: [
          PopupMenuButton<String>(
            icon: const Icon(Icons.more_vert_rounded, color: AppColors.textPrimary),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            onSelected: (value) {
              if (value == 'report') _showReportMenu();
            },
            itemBuilder: (_) => [
              PopupMenuItem(
                value: 'report',
                child: Row(
                  children: const [
                    Icon(Icons.analytics_rounded, color: AppColors.primary, size: 20),
                    SizedBox(width: 12),
                    Text('Generate Report', style: TextStyle(fontWeight: FontWeight.w700)),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
      body: Column(
        children: [
          // Date navigator
          Container(
            padding: const EdgeInsets.symmetric(vertical: 12),
            decoration: BoxDecoration(
              color: Colors.white,
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withOpacity(0.03),
                  blurRadius: 8,
                  offset: const Offset(0, 2),
                ),
              ],
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                IconButton(
                  icon: const Icon(Icons.chevron_left_rounded, color: AppColors.textPrimary, size: 28),
                  onPressed: () => _changeDate(-1),
                ),
                GestureDetector(
                  onTap: _pickDate,
                  child: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
                    decoration: BoxDecoration(
                      color: const Color(0xFFF1F5F9),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Row(
                      children: [
                        Text(
                          dateLabel,
                          style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16, color: AppColors.textPrimary),
                        ),
                        const SizedBox(width: 8),
                        const Icon(Icons.calendar_month_rounded, color: AppColors.primary, size: 18),
                      ],
                    ),
                  ),
                ),
                IconButton(
                  icon: Icon(
                    Icons.chevron_right_rounded,
                    color: isToday ? AppColors.textMuted.withOpacity(0.3) : AppColors.textPrimary,
                    size: 28,
                  ),
                  onPressed: isToday ? null : () => _changeDate(1),
                ),
              ],
            ),
          ),

          // Meal list
          Expanded(
            child: _isLoading
                ? const Center(child: CircularProgressIndicator(color: AppColors.primary))
                : _error != null
                    ? Center(child: Text(_error!, style: const TextStyle(color: Colors.red)))
                    : _meals.isEmpty
                        ? Center(
                            child: Column(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Icon(Icons.restaurant_rounded, size: 64, color: AppColors.textMuted.withOpacity(0.3)),
                                const SizedBox(height: 16),
                                const Text(
                                  'No meals logged this day.',
                                  style: TextStyle(color: AppColors.textMuted, fontSize: 15),
                                ),
                              ],
                            ),
                          )
                        : RefreshIndicator(
                            color: AppColors.primary,
                            onRefresh: _loadMeals,
                            child: ListView.builder(
                              padding: const EdgeInsets.all(16),
                              itemCount: _meals.length,
                              itemBuilder: (context, index) => _buildMealTile(_meals[index]),
                            ),
                          ),
          ),
        ],
      ),
    );
  }

  Widget _buildMealTile(dynamic meal) {
    final foodItem = meal['food_item'] ?? {};
    final name = foodItem['name'] ?? 'Unknown';
    final calories = (foodItem['calories'] ?? 0).toDouble();
    final protein = (foodItem['protein'] ?? 0).toDouble();
    final carbs = (foodItem['carbs'] ?? 0).toDouble();
    final fats = (foodItem['fats'] ?? 0).toDouble();
    final mealType = meal['meal_type'] ?? 'Meal';
    final consumedAt = meal['consumed_at'] != null
        ? DateFormat.jm().format(DateTime.parse(meal['consumed_at']).toLocal())
        : '';
    final quantity = (meal['quantity'] ?? 1.0).toDouble();

    final icon = _getIconForMealType(mealType);

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: AppColors.border.withOpacity(0.5)),
      ),
      child: Row(
        children: [
          // Meal type icon
          Container(
            width: 48,
            height: 48,
            decoration: BoxDecoration(
              color: AppColors.primary.withOpacity(0.08),
              borderRadius: BorderRadius.circular(14),
            ),
            child: Icon(icon, color: AppColors.primary, size: 24),
          ),
          const SizedBox(width: 14),

          // Info
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15, color: AppColors.textPrimary),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                const SizedBox(height: 2),
                Text(
                  '$mealType • $consumedAt${quantity != 1.0 ? ' • ${quantity}x' : ''}',
                  style: const TextStyle(color: AppColors.textMuted, fontSize: 12),
                ),
                const SizedBox(height: 8),
                Row(
                  children: [
                    _chip('${(calories * quantity).toInt()} kcal', Colors.orange),
                    const SizedBox(width: 6),
                    _chip('P ${(protein * quantity).toStringAsFixed(0)}g', AppColors.protein),
                    const SizedBox(width: 6),
                    _chip('C ${(carbs * quantity).toStringAsFixed(0)}g', AppColors.carbs),
                    const SizedBox(width: 6),
                    _chip('F ${(fats * quantity).toStringAsFixed(0)}g', AppColors.fats),
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _chip(String label, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(6),
      ),
      child: Text(label, style: TextStyle(color: color, fontWeight: FontWeight.w700, fontSize: 10)),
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
}
