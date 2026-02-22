import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/widgets/custom_button.dart';
import '../providers/auth_provider.dart';
import '../models/user_model.dart';

class ProfileSetupScreen extends ConsumerStatefulWidget {
  const ProfileSetupScreen({super.key});

  @override
  ConsumerState<ProfileSetupScreen> createState() => _ProfileSetupScreenState();
}

class _ProfileSetupScreenState extends ConsumerState<ProfileSetupScreen> {
  String _selectedGender = 'Male';
  String _selectedActivityLevel = 'Active';
  final List<String> _dietaryRestrictions = [];

  final _ageController = TextEditingController();
  final _heightController = TextEditingController();
  final _weightController = TextEditingController();

  @override
  void dispose() {
    _ageController.dispose();
    _heightController.dispose();
    _weightController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Complete Your Profile', style: TextStyle(fontWeight: FontWeight.w800)),
        centerTitle: true,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Help us personalize your health journey',
              style: Theme.of(context).textTheme.bodyLarge?.copyWith(color: AppColors.textSecondary),
            ),
            const SizedBox(height: 32),
            
            // Age, Height, Weight Row
            Row(
              children: [
                Expanded(child: _buildMiniInput('Age', '25', _ageController)),
                const SizedBox(width: 16),
                Expanded(child: _buildMiniInput('Height (cm)', '175', _heightController)),
                const SizedBox(width: 16),
                Expanded(child: _buildMiniInput('Weight (kg)', '70', _weightController)),
              ],
            ),
            
            const SizedBox(height: 32),
            const Text('Gender', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
            const SizedBox(height: 12),
            _buildGenderSelector(),
            
            const SizedBox(height: 32),
            const Text('Select Your Activity Level', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
            const SizedBox(height: 12),
            _buildActivityLevelCard('Sedentary', 'Office job, little to no exercise', Icons.chair_rounded),
            const SizedBox(height: 12),
            _buildActivityLevelCard('Active', 'Regular exercise 3-5 days/week', Icons.directions_run_rounded),
            const SizedBox(height: 12),
            _buildActivityLevelCard('Very Active', 'Intense daily training or physical job', Icons.fitness_center_rounded),
            
            const SizedBox(height: 32),
            const Text('Dietary Restrictions', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
            const SizedBox(height: 12),
            _buildDietaryToggle('Vegetarian'),
            _buildDietaryToggle('Vegan'),
            _buildDietaryToggle('Gluten-Free'),
            
            const SizedBox(height: 48),
            CustomButton(
              text: ref.watch(authProvider).isLoading ? 'Saving...' : 'Complete Setup',
              isLoading: ref.watch(authProvider).isLoading,
              onPressed: () {
                if (ref.read(authProvider).isLoading) return;

                () async {
                  final age = int.tryParse(_ageController.text);
                  final height = double.tryParse(_heightController.text);
                  final weight = double.tryParse(_weightController.text);

                  if (age == null || height == null || weight == null) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(
                        content: Text('Please fill all health metrics properly'),
                        backgroundColor: Colors.red,
                      ),
                    );
                    return;
                  }

                  final currentUser = ref.read(authProvider).user;
                  if (currentUser == null) return;

                  final updatedUser = currentUser.copyWith(
                    age: age,
                    height: height,
                    weight: weight,
                    gender: _selectedGender,
                    activityLevel: _selectedActivityLevel,
                    dietaryRestrictions: _dietaryRestrictions,
                  );

                  await ref.read(authProvider.notifier).updateProfile(updatedUser);

                  if (!context.mounted) return;
                  final error = ref.read(authProvider).error;

                  if (error != null) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(
                        content: Text(error),
                        backgroundColor: Colors.red,
                      ),
                    );
                  } else {
                    context.go('/home');
                  }
                }();
              },
            ),
            const SizedBox(height: 24),
          ],
        ),
      ),
    );
  }

  Widget _buildMiniInput(String label, String hint, TextEditingController controller) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(label, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 12)),
        const SizedBox(height: 8),
        TextField(
          controller: controller,
          keyboardType: TextInputType.number,
          decoration: InputDecoration(
            hintText: hint,
            contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
          ),
        ),
      ],
    );
  }

  Widget _buildGenderSelector() {
    return Container(
      decoration: BoxDecoration(
        color: const Color(0xFFF1F5F9),
        borderRadius: BorderRadius.circular(12),
      ),
      padding: const EdgeInsets.all(4),
      child: Row(
        children: ['Male', 'Female', 'Other'].map((gender) {
          final isSelected = _selectedGender == gender;
          return Expanded(
            child: GestureDetector(
              onTap: () => setState(() => _selectedGender = gender),
              child: Container(
                padding: const EdgeInsets.symmetric(vertical: 12),
                decoration: BoxDecoration(
                  color: isSelected ? Colors.white : Colors.transparent,
                  borderRadius: BorderRadius.circular(10),
                  boxShadow: isSelected ? [BoxShadow(color: Colors.black.withOpacity(0.05), blurRadius: 4, offset: const Offset(0, 2))] : null,
                ),
                child: Center(
                  child: Text(
                    gender,
                    style: TextStyle(
                      fontWeight: isSelected ? FontWeight.w700 : FontWeight.w500,
                      color: isSelected ? AppColors.textPrimary : AppColors.textSecondary,
                    ),
                  ),
                ),
              ),
            ),
          );
        }).toList(),
      ),
    );
  }

  Widget _buildActivityLevelCard(String title, String subtitle, IconData icon) {
    final isSelected = _selectedActivityLevel == title;
    return GestureDetector(
      onTap: () => setState(() => _selectedActivityLevel = title),
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: isSelected ? AppColors.primary.withOpacity(0.05) : Colors.white,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
            color: isSelected ? AppColors.primary : AppColors.border,
            width: isSelected ? 2 : 1,
          ),
        ),
        child: Row(
          children: [
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: isSelected ? AppColors.primary.withOpacity(0.1) : const Color(0xFFF1F5F9),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, color: isSelected ? AppColors.primary : AppColors.textMuted),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(title, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16)),
                  const SizedBox(height: 2),
                  Text(subtitle, style: const TextStyle(color: AppColors.textSecondary, fontSize: 12)),
                ],
              ),
            ),
            if (isSelected)
              const Icon(Icons.check_circle_rounded, color: AppColors.primary)
            else
              const Icon(Icons.radio_button_off_rounded, color: AppColors.border),
          ],
        ),
      ),
    );
  }

  Widget _buildDietaryToggle(String diet) {
    final isSelected = _dietaryRestrictions.contains(diet);
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: SwitchListTile(
        title: Text(diet, style: const TextStyle(fontWeight: FontWeight.w600)),
        value: isSelected,
        onChanged: (val) {
          setState(() {
            if (val) _dietaryRestrictions.add(diet);
            else _dietaryRestrictions.remove(diet);
          });
        },
        activeColor: AppColors.primary,
        contentPadding: EdgeInsets.zero,
      ),
    );
  }
}
