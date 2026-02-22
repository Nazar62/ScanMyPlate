import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import '../../../core/theme/app_colors.dart';
import '../../../core/constants/api_constants.dart';
import '../../auth/providers/auth_provider.dart';

class ProfileScreen extends ConsumerStatefulWidget {
  const ProfileScreen({super.key});

  @override
  ConsumerState<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends ConsumerState<ProfileScreen> {
  Map<String, dynamic>? _user;
  bool _isLoading = true;
  bool _isSaving = false;

  @override
  void initState() {
    super.initState();
    _loadProfile();
  }

  String? get _token => ref.read(authProvider).token;

  Future<void> _loadProfile() async {
    if (_token == null) return;
    setState(() => _isLoading = true);

    try {
      final response = await http.get(
        Uri.parse('${ApiConstants.baseUrl}/auth/me'),
        headers: {'Authorization': 'Bearer $_token'},
      );

      if (response.statusCode == 200) {
        setState(() {
          _user = json.decode(response.body);
          _isLoading = false;
        });
      } else {
        setState(() => _isLoading = false);
      }
    } catch (e) {
      setState(() => _isLoading = false);
    }
  }

  Future<void> _updateProfile(Map<String, dynamic> updates) async {
    if (_token == null) return;
    setState(() => _isSaving = true);

    try {
      final response = await http.put(
        Uri.parse('${ApiConstants.baseUrl}/auth/me'),
        headers: {
          'Authorization': 'Bearer $_token',
          'Content-Type': 'application/json',
        },
        body: json.encode(updates),
      );

      if (response.statusCode == 200) {
        setState(() {
          _user = json.decode(response.body);
          _isSaving = false;
        });
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: const Text('✅ Profile updated!'),
              backgroundColor: AppColors.primary,
              behavior: SnackBarBehavior.floating,
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            ),
          );
        }
      } else {
        setState(() => _isSaving = false);
      }
    } catch (e) {
      setState(() => _isSaving = false);
    }
  }

  void _logout() {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
        title: const Text('Log Out', style: TextStyle(fontWeight: FontWeight.w900)),
        content: const Text('Are you sure you want to log out?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Cancel'),
          ),
          TextButton(
            onPressed: () {
              Navigator.pop(ctx);
              ref.read(authProvider.notifier).logout();
              context.go('/login');
            },
            child: const Text('Log Out', style: TextStyle(color: AppColors.error)),
          ),
        ],
      ),
    );
  }

  String _getInitials(String? name) {
    if (name == null || name.isEmpty) return '?';
    final parts = name.trim().split(' ');
    if (parts.length >= 2) {
      return '${parts[0][0]}${parts[1][0]}'.toUpperCase();
    }
    return parts[0][0].toUpperCase();
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator(color: AppColors.primary)),
      );
    }

    final name = _user?['full_name'] ?? 'User';
    final email = _user?['email'] ?? '';
    final age = _user?['age'];
    final height = _user?['height'];
    final weight = _user?['weight'];
    final gender = _user?['gender'];
    final activityLevel = _user?['activity_level'];
    final restrictions = (_user?['dietary_restrictions'] as List?)?.cast<String>() ?? [];

    return Scaffold(
      appBar: AppBar(
        title: const Text('Profile', style: TextStyle(fontWeight: FontWeight.w900)),
        centerTitle: true,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
        child: Column(
          children: [
            // ── Avatar & Name ──
            Container(
              width: 88,
              height: 88,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: [AppColors.primary, AppColors.primary.withOpacity(0.7)],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
                shape: BoxShape.circle,
                boxShadow: [
                  BoxShadow(
                    color: AppColors.primary.withOpacity(0.3),
                    blurRadius: 20,
                    offset: const Offset(0, 6),
                  ),
                ],
              ),
              child: Center(
                child: Text(
                  _getInitials(name),
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w900,
                    fontSize: 32,
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
            Text(
              name,
              style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 22, color: AppColors.textPrimary),
            ),
            const SizedBox(height: 4),
            Text(
              email,
              style: const TextStyle(color: AppColors.textMuted, fontSize: 14),
            ),
            const SizedBox(height: 32),

            // ── Personal Info Card ──
            _buildSectionCard(
              title: 'Personal Info',
              icon: Icons.person_rounded,
              children: [
                _infoRow('Age', age != null ? '$age years' : 'Not set'),
                _infoRow('Height', height != null ? '${height.toStringAsFixed(0)} cm' : 'Not set'),
                _infoRow('Weight', weight != null ? '${weight.toStringAsFixed(1)} kg' : 'Not set'),
                _infoRow('Gender', gender ?? 'Not set'),
                _infoRow('Activity Level', activityLevel ?? 'Not set'),
              ],
            ),
            const SizedBox(height: 16),

            // ── Dietary Restrictions ──
            _buildSectionCard(
              title: 'Dietary Restrictions',
              icon: Icons.eco_rounded,
              children: [
                if (restrictions.isEmpty)
                  const Padding(
                    padding: EdgeInsets.symmetric(vertical: 8),
                    child: Text('No restrictions set', style: TextStyle(color: AppColors.textMuted, fontSize: 14)),
                  )
                else
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: restrictions.map((r) => Container(
                      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                      decoration: BoxDecoration(
                        color: AppColors.primary.withOpacity(0.1),
                        borderRadius: BorderRadius.circular(20),
                        border: Border.all(color: AppColors.primary.withOpacity(0.3)),
                      ),
                      child: Text(
                        r,
                        style: const TextStyle(
                          color: AppColors.primary,
                          fontWeight: FontWeight.w700,
                          fontSize: 13,
                        ),
                      ),
                    )).toList(),
                  ),
              ],
            ),
            const SizedBox(height: 28),

            // ── Edit Profile Button ──
            SizedBox(
              width: double.infinity,
              height: 54,
              child: ElevatedButton.icon(
                onPressed: () => _showEditProfileSheet(),
                icon: const Icon(Icons.edit_rounded, size: 20),
                label: const Text('Edit Profile', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 15)),
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppColors.primary,
                  foregroundColor: Colors.white,
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                  elevation: 0,
                ),
              ),
            ),
            const SizedBox(height: 12),

            // ── Log Out Button ──
            SizedBox(
              width: double.infinity,
              height: 54,
              child: OutlinedButton.icon(
                onPressed: _logout,
                icon: const Icon(Icons.logout_rounded, size: 20, color: AppColors.error),
                label: const Text('Log Out', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 15, color: AppColors.error)),
                style: OutlinedButton.styleFrom(
                  side: const BorderSide(color: AppColors.error, width: 1.5),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                ),
              ),
            ),
            const SizedBox(height: 40),
          ],
        ),
      ),
    );
  }

  Widget _buildSectionCard({required String title, required IconData icon, required List<Widget> children}) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: AppColors.border.withOpacity(0.5)),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.03),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(icon, color: AppColors.primary, size: 20),
              const SizedBox(width: 8),
              Text(title, style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 16, color: AppColors.textPrimary)),
            ],
          ),
          const SizedBox(height: 16),
          ...children,
        ],
      ),
    );
  }

  Widget _infoRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(color: AppColors.textSecondary, fontSize: 14)),
          Text(
            value,
            style: TextStyle(
              fontWeight: FontWeight.w700,
              fontSize: 14,
              color: value == 'Not set' ? AppColors.textMuted : AppColors.textPrimary,
            ),
          ),
        ],
      ),
    );
  }

  // ── EDIT PROFILE BOTTOM SHEET ──
  void _showEditProfileSheet() {
    final nameCtrl = TextEditingController(text: _user?['full_name'] ?? '');
    final ageCtrl = TextEditingController(text: _user?['age']?.toString() ?? '');
    final heightCtrl = TextEditingController(text: _user?['height']?.toString() ?? '');
    final weightCtrl = TextEditingController(text: _user?['weight']?.toString() ?? '');
    String gender = _user?['gender'] ?? '';
    String activityLevel = _user?['activity_level'] ?? '';
    final restrictionsCtrl = TextEditingController(
      text: ((_user?['dietary_restrictions'] as List?)?.cast<String>() ?? []).join(', '),
    );

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (ctx) => Padding(
        padding: EdgeInsets.fromLTRB(24, 24, 24, MediaQuery.of(ctx).viewInsets.bottom + 24),
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Edit Profile', style: TextStyle(fontWeight: FontWeight.w900, fontSize: 20)),
              const SizedBox(height: 20),
              _editField('Full Name', nameCtrl, TextInputType.name),
              const SizedBox(height: 12),
              _editField('Age', ageCtrl, TextInputType.number),
              const SizedBox(height: 12),
              _editField('Height (cm)', heightCtrl, TextInputType.number),
              const SizedBox(height: 12),
              _editField('Weight (kg)', weightCtrl, TextInputType.number),
              const SizedBox(height: 12),
              // Gender dropdown
              DropdownButtonFormField<String>(
                value: gender.isNotEmpty ? gender : null,
                decoration: InputDecoration(
                  labelText: 'Gender',
                  filled: true,
                  fillColor: const Color(0xFFF1F5F9),
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide.none),
                ),
                items: ['Male', 'Female', 'Other'].map((g) => DropdownMenuItem(value: g, child: Text(g))).toList(),
                onChanged: (val) => gender = val ?? '',
              ),
              const SizedBox(height: 12),
              // Activity level dropdown
              DropdownButtonFormField<String>(
                value: activityLevel.isNotEmpty ? activityLevel : null,
                decoration: InputDecoration(
                  labelText: 'Activity Level',
                  filled: true,
                  fillColor: const Color(0xFFF1F5F9),
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide.none),
                ),
                items: ['Sedentary', 'Light', 'Moderate', 'Active', 'Very Active']
                    .map((a) => DropdownMenuItem(value: a, child: Text(a)))
                    .toList(),
                onChanged: (val) => activityLevel = val ?? '',
              ),
              const SizedBox(height: 12),
              _editField('Dietary Restrictions (comma-separated)', restrictionsCtrl, TextInputType.text),
              const SizedBox(height: 24),
              SizedBox(
                width: double.infinity,
                height: 52,
                child: ElevatedButton(
                  onPressed: () {
                    Navigator.pop(ctx);
                    final updates = <String, dynamic>{};
                    if (nameCtrl.text.isNotEmpty) updates['full_name'] = nameCtrl.text;
                    if (ageCtrl.text.isNotEmpty) updates['age'] = int.tryParse(ageCtrl.text);
                    if (heightCtrl.text.isNotEmpty) updates['height'] = double.tryParse(heightCtrl.text);
                    if (weightCtrl.text.isNotEmpty) updates['weight'] = double.tryParse(weightCtrl.text);
                    if (gender.isNotEmpty) updates['gender'] = gender;
                    if (activityLevel.isNotEmpty) updates['activity_level'] = activityLevel;
                    if (restrictionsCtrl.text.isNotEmpty) {
                      updates['dietary_restrictions'] = restrictionsCtrl.text.split(',').map((s) => s.trim()).where((s) => s.isNotEmpty).toList();
                    } else {
                      updates['dietary_restrictions'] = [];
                    }
                    _updateProfile(updates);
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.primary,
                    foregroundColor: Colors.white,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                  ),
                  child: _isSaving
                      ? const SizedBox(width: 24, height: 24, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
                      : const Text('Save Changes', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 15)),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _editField(String label, TextEditingController ctrl, TextInputType type) {
    return TextField(
      controller: ctrl,
      keyboardType: type,
      decoration: InputDecoration(
        labelText: label,
        filled: true,
        fillColor: const Color(0xFFF1F5F9),
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide.none),
      ),
    );
  }
}
