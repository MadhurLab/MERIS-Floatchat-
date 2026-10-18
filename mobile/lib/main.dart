import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
const String _apiBaseUrl = String.fromEnvironment(
  'MERIS_API_BASE_URL',
  defaultValue: 'http://10.0.2.2:8000',
);

void main() {
  runApp(const MerisApp());
}

class MerisApp extends StatelessWidget {
  const MerisApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'MERIS',
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF080D1A),
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF8B7CFF),
          brightness: Brightness.dark,
        ),
        useMaterial3: true,
      ),
      home: const MerisHome(),
    );
  }
}

class MerisHome extends StatefulWidget {
  const MerisHome({super.key});

  @override
  State<MerisHome> createState() => _MerisHomeState();
}

class _MerisHomeState extends State<MerisHome> {
  int _selectedIndex = 0;
  bool _isLoading = false;

  final TextEditingController _queryController = TextEditingController();

  final List<String> _history = [];
  static const String _historyStorageKey = 'meris_query_history';
  static const int _maxHistoryEntries = 50;

  @override
  void initState() {
    super.initState();
    _loadHistory();
  }

  Future<void> _loadHistory() async {
    final preferences = await SharedPreferences.getInstance();
    final savedHistory =
        preferences.getStringList(_historyStorageKey) ?? <String>[];

    if (!mounted) return;

    setState(() {
      _history
        ..clear()
        ..addAll(savedHistory.take(_maxHistoryEntries));
    });
  }

  Future<void> _saveHistory() async {
    final preferences = await SharedPreferences.getInstance();
    await preferences.setStringList(
      _historyStorageKey,
      _history.take(_maxHistoryEntries).toList(),
    );
  }

  Future<void> _clearHistory() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Clear history?'),
        content: const Text(
          'This will permanently remove all saved queries from this device.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext, false),
            child: const Text('Cancel'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(dialogContext, true),
            child: const Text('Clear'),
          ),
        ],
      ),
    );

    if (confirmed != true || !mounted) return;

    setState(() {
      _history.clear();
    });

    try {
      final preferences = await SharedPreferences.getInstance();
      await preferences.remove(_historyStorageKey);
    } catch (error) {
      debugPrint('Could not clear saved MERIS history: $error');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Could not clear saved history.')),
        );
      }
    }
  }
Future<void> _submitQuery(String query) async {
  final cleaned = query.trim();

  if (cleaned.isEmpty || _isLoading) {
    return;
  }

  setState(() {
    _isLoading = true;
    _history.remove(cleaned);
    _history.insert(0, cleaned);
    if (_history.length > _maxHistoryEntries) {
      _history.removeRange(_maxHistoryEntries, _history.length);
    }
    _queryController.clear();
  });

  try {
    await _saveHistory();
  } catch (error) {
    debugPrint('Could not save MERIS history: $error');
  }
  try {
    final response = await http
        .post(
          Uri.parse('$_apiBaseUrl/api/query'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'message': cleaned}),
        )
        .timeout(const Duration(seconds: 45));

    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw Exception('Server returned HTTP ${response.statusCode}');
    }

    final data = jsonDecode(response.body) as Map<String, dynamic>;
    final result = data['result'] as Map<String, dynamic>? ?? {};
    final parsed = data['parsed_query'] as Map<String, dynamic>? ?? {};

    String message;

    if (parsed['status'] == 'clarification_required') {
      message = parsed['clarification_question']?.toString()
          ?? 'Please clarify your scientific query.';
    } else if (result['success'] == true) {
      final values = result['values'] as List<dynamic>? ?? [];
      final lines = <String>[];

      for (final item in values.take(12)) {
        if (item is Map<String, dynamic>) {
          final column = item['column']?.toString() ?? 'Result';
          final value = item['value']?.toString() ?? 'Unavailable';
          lines.add('$column: $value');
        }
      }

      message = lines.isEmpty
          ? (result['message']?.toString() ?? 'Query completed.')
          : lines.join('\n');
    } else {
      message = result['clarification_question']?.toString()
          ?? result['error']?.toString()
          ?? 'MERIS could not complete this query.';
    }

    if (!mounted) return;

    
    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('MERIS results'),
        content: ConstrainedBox(
          constraints: const BoxConstraints(maxHeight: 360),
          child: SingleChildScrollView(
            child: SelectableText(message),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: const Text('Close'),
          ),
        ],
      ),
    );
  } catch (error) {
    if (!mounted) return;

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text('Could not reach MERIS: $error'),
        behavior: SnackBarBehavior.floating,
      ),
    );
  } finally {
    if (mounted) {
      setState(() {
        _isLoading = false;
      });
    }
  }
}

  void _useSuggestion(String query) {
    _queryController.text = query;
    _queryController.selection = TextSelection.fromPosition(
      TextPosition(offset: _queryController.text.length),
    );
  }

  @override
  void dispose() {
    _queryController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final pages = <Widget>[_buildHome(), _buildExplore(), _buildHistory()];

    return Scaffold(
      body: SafeArea(child: pages[_selectedIndex]),
      bottomNavigationBar: _buildBottomNavigation(),
    );
  }

  // ============================================================
  // HOME
  // ============================================================

  Widget _buildHome() {
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(20, 20, 20, 28),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildHeader(),

          const SizedBox(height: 30),

          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(22),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [
                  Color(0xFF142942),
                  Color(0xFF191D3B),
                  Color(0xFF17182E),
                ],
              ),
              borderRadius: BorderRadius.circular(26),
              border: Border.all(color: const Color(0xFF303654)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 11,
                    vertical: 7,
                  ),
                  decoration: BoxDecoration(
                    color: const Color(0xFF293250),
                    borderRadius: BorderRadius.circular(30),
                  ),
                  child: const Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(
                        Icons.auto_awesome_rounded,
                        size: 15,
                        color: Color(0xFFB7A5FF),
                      ),
                      SizedBox(width: 7),
                      Text(
                        'OCEAN INTELLIGENCE',
                        style: TextStyle(
                          fontSize: 10,
                          letterSpacing: 1.1,
                          fontWeight: FontWeight.w700,
                          color: Color(0xFFD3D0FF),
                        ),
                      ),
                    ],
                  ),
                ),

                const SizedBox(height: 20),

                const Text(
                  'Discover what lies beneath.',
                  style: TextStyle(
                    fontSize: 29,
                    height: 1.15,
                    fontWeight: FontWeight.w800,
                    letterSpacing: -0.8,
                    color: Color(0xFFF1F3FF),
                  ),
                ),

                const SizedBox(height: 10),

                const Text(
                  'Explore ocean observations with natural-language questions.',
                  style: TextStyle(
                    fontSize: 14,
                    height: 1.5,
                    color: Color(0xFFABB7D0),
                  ),
                ),

                const SizedBox(height: 22),

                _buildQueryBox(),
              ],
            ),
          ),

          const SizedBox(height: 30),

          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              _buildSectionTitle('Start exploring'),
              const Text(
                'QUICK QUERIES',
                style: TextStyle(
                  fontSize: 9,
                  letterSpacing: 1.1,
                  fontWeight: FontWeight.w700,
                  color: Color(0xFF8795B5),
                ),
              ),
            ],
          ),

          const SizedBox(height: 14),

          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: _buildSuggestionCard(
                  icon: Icons.thermostat_rounded,
                  title: 'Temperature',
                  subtitle: 'Thermal observations',
                  query: 'Show ocean temperature data',
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: _buildSuggestionCard(
                  icon: Icons.water_drop_rounded,
                  title: 'Salinity',
                  subtitle: 'Ocean salt levels',
                  query: 'Show ocean salinity data',
                ),
              ),
            ],
          ),

          const SizedBox(height: 24),

          _buildLargeAction(
            icon: Icons.public_rounded,
            title: 'Explore ocean floats',
            subtitle: 'Discover platforms and measurements',
            onTap: () {
              setState(() {
                _selectedIndex = 1;
              });
            },
          ),

          const SizedBox(height: 30),

          _buildSectionTitle('Built for discovery'),

          const SizedBox(height: 14),

          _buildCapability(
            Icons.chat_bubble_outline_rounded,
            'Ask in plain language',
            'Explore ocean data without writing SQL.',
          ),

          _buildCapability(
            Icons.travel_explore_rounded,
            'Explore observations',
            'Work with floats, regions and measurements.',
          ),

          _buildCapability(
            Icons.query_stats_rounded,
            'Investigate the data',
            'Ask scientific questions about ocean variables.',
          ),
        ],
      ),
    );
  }
  // HEADER
  // ============================================================

  Widget _buildHeader() {
    return Row(
      children: [
        Container(
          width: 46,
          height: 46,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(14),
            gradient: const LinearGradient(
              colors: [Color(0xFF65D7FF), Color(0xFF7770FF)],
            ),
          ),
          child: const Icon(Icons.waves_rounded, color: Colors.white, size: 25),
        ),

        const SizedBox(width: 12),

        const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'MERIS',
              style: TextStyle(
                fontSize: 21,
                fontWeight: FontWeight.w800,
                letterSpacing: 1.4,
              ),
            ),
            Text(
              'Ocean Intelligence',
              style: TextStyle(fontSize: 11, color: Color(0xFF7E9AAC)),
            ),
          ],
        ),

        const Spacer(),

        Container(
          width: 42,
          height: 42,
          decoration: BoxDecoration(
            color: const Color(0xFF11192A),
            borderRadius: BorderRadius.circular(14),
          ),
          child: IconButton(
            onPressed: () {},
            icon: const Icon(Icons.settings_outlined, size: 20),
          ),
        ),
      ],
    );
  }

  // ============================================================
  // QUERY BOX
  // ============================================================

 
Widget _buildQueryBox() {
  return AnimatedContainer(
    duration: const Duration(milliseconds: 250),
    padding: const EdgeInsets.all(18),
    decoration: BoxDecoration(
      color: const Color(0xFF101829),
      borderRadius: BorderRadius.circular(24),
      border: Border.all(
        color: const Color(0xFF183445),
        width: 1,
      ),
      boxShadow: [
        BoxShadow(
          color: Colors.black.withValues(alpha: 0.18),
          blurRadius: 20,
          offset: const Offset(0, 10),
        ),
      ],
    ),
    child: Column(
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Expanded(
              child: TextField(
                controller: _queryController,
                minLines: 1,
                maxLines: 4,
                textInputAction: TextInputAction.send,
                style: const TextStyle(
                  fontSize: 16,
                  height: 1.4,
                ),
                decoration: const InputDecoration(
                  border: InputBorder.none,
                  hintText: 'Ask MERIS anything...',
                  hintStyle: TextStyle(
                    color: Color(0xFF668091),
                  ),
                ),
                onSubmitted: _submitQuery,
              ),
            ),
            const SizedBox(width: 10),
            _buildCircleButton(
              icon: _isLoading
                  ? Icons.hourglass_top_rounded
                  : Icons.arrow_upward_rounded,
              onTap: _isLoading
                  ? () {}
                  : () => _submitQuery(_queryController.text),
            ),
          ],
        ),
      ],
    ),
  );
}

  Widget _buildCircleButton({
    required IconData icon,
    required VoidCallback onTap,
    bool active = false,
  }) {
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        width: 48,
        height: 48,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          gradient: active
              ? const LinearGradient(
                  colors: [Color(0xFFFF5470), Color(0xFFFF8A5B)],
                )
              : const LinearGradient(
                  colors: [Color(0xFF42D9FF), Color(0xFF3478FF)],
                ),
        ),
        child: Icon(icon, color: Colors.white),
      ),
    );
  }

  // ============================================================
  // SUGGESTIONS
  // ============================================================

  Widget _buildSuggestionCard({
    required IconData icon,
    required String title,
    required String subtitle,
    required String query,
  }) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: () => _useSuggestion(query),
        borderRadius: BorderRadius.circular(20),
        child: Container(
          constraints: const BoxConstraints(minHeight: 156),
          padding: const EdgeInsets.all(15),
          decoration: BoxDecoration(
            color: const Color(0xFF101829),
            borderRadius: BorderRadius.circular(20),
            border: Border.all(color: const Color(0xFF252D45)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              Container(
                width: 38,
                height: 38,
                decoration: BoxDecoration(
                  color: const Color(0xFF242342),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(
                  icon,
                  color: const Color(0xFFB5A7FF),
                  size: 21,
                ),
              ),
              const SizedBox(height: 13),
              Text(
                title,
                maxLines: 1,
                softWrap: false,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(
                  fontWeight: FontWeight.w700,
                  fontSize: 14,
                ),
              ),
              const SizedBox(height: 5),
              Text(
                subtitle,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(
                  color: Color(0xFF9AA7C2),
                  fontSize: 11,
                  height: 1.35,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
  // LARGE ACTION
  // ============================================================

  Widget _buildLargeAction({
    required IconData icon,
    required String title,
    required String subtitle,
    required VoidCallback onTap,
  }) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(18),
        decoration: BoxDecoration(
          gradient: const LinearGradient(
            colors: [Color(0xFF102D40), Color(0xFF0C1E2C)],
          ),
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: const Color(0xFF1D485D)),
        ),
        child: Row(
          children: [
            Container(
              width: 48,
              height: 48,
              decoration: BoxDecoration(
                color: const Color(0xFF153F54),
                borderRadius: BorderRadius.circular(15),
              ),
              child: Icon(icon, color: const Color(0xFF8CD9FF)),
            ),

            const SizedBox(width: 15),

            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(
                      fontWeight: FontWeight.w700,
                      fontSize: 15,
                    ),
                  ),

                  const SizedBox(height: 4),

                  Text(
                    subtitle,
                    style: const TextStyle(
                      color: Color(0xFF718B9B),
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),

            const Icon(
              Icons.arrow_forward_ios_rounded,
              size: 15,
              color: Color(0xFF648192),
            ),
          ],
        ),
      ),
    );
  }

  // ============================================================
  // CAPABILITIES
  // ============================================================

  Widget _buildCapability(IconData icon, String title, String subtitle) {
    return Container(
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFF101829),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: const Color(0xFF252D45)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 38,
            height: 38,
            decoration: BoxDecoration(
              color: const Color(0xFF242342),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(
              icon,
              size: 20,
              color: const Color(0xFFB5A7FF),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  subtitle,
                  style: const TextStyle(
                    fontSize: 11,
                    height: 1.4,
                    color: Color(0xFF9AA7C2),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
  Widget _buildSectionTitle(String title) {
    return Text(
      title,
      style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700),
    );
  }

  // ============================================================
  // EXPLORE
  // ============================================================

  void _selectExploreQuery(String query) {
    _useSuggestion(query);
    setState(() {
      _selectedIndex = 0;
    });
  }

  void _showFeatureUnavailable(String feature) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text('$feature is not available yet.'),
        behavior: SnackBarBehavior.floating,
      ),
    );
  }
  Widget _buildExplore() {
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(20, 20, 20, 28),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildHeader(),

          const SizedBox(height: 30),

          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(22),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [
                  Color(0xFF192440),
                  Color(0xFF191B35),
                  Color(0xFF111829),
                ],
              ),
              borderRadius: BorderRadius.circular(25),
              border: Border.all(color: const Color(0xFF303653)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(
                  Icons.travel_explore_rounded,
                  size: 30,
                  color: Color(0xFFB5A7FF),
                ),
                const SizedBox(height: 18),
                const Text(
                  'Explore the ocean.',
                  style: TextStyle(
                    fontSize: 27,
                    height: 1.15,
                    fontWeight: FontWeight.w800,
                    letterSpacing: -0.6,
                  ),
                ),
                const SizedBox(height: 9),
                const Text(
                  'Choose a data category to prepare a question for MERIS.',
                  style: TextStyle(
                    fontSize: 13,
                    height: 1.5,
                    color: Color(0xFF9AA7C2),
                  ),
                ),
              ],
            ),
          ),

          const SizedBox(height: 28),

          _buildSectionTitle('Discover data'),

          const SizedBox(height: 7),

          const Text(
            'Select a category to get started.',
            style: TextStyle(
              fontSize: 12,
              color: Color(0xFF9AA7C2),
            ),
          ),

          const SizedBox(height: 18),

          _buildExploreCard(
            Icons.map_rounded,
            'Ocean Map',
            'Explore Argo floats and ocean regions.',
            onTap: () => _showFeatureUnavailable('Ocean Map'),
          ),

          _buildExploreCard(
            Icons.thermostat_rounded,
            'Temperature',
            'Prepare a temperature query.',
            onTap: () => _selectExploreQuery('Show ocean temperature data'),
          ),

          _buildExploreCard(
            Icons.water_drop_rounded,
            'Salinity',
            'Prepare a salinity query.',
            onTap: () => _selectExploreQuery('Show ocean salinity data'),
          ),

          _buildExploreCard(
            Icons.air_rounded,
            'Oxygen',
            'Prepare an oxygen query.',
            onTap: () => _selectExploreQuery('Show ocean oxygen data'),
          ),
        ],
      ),
    );
  }
  Widget _buildExploreCard(
    IconData icon,
    String title,
    String subtitle, {
    required VoidCallback onTap,
  }) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: const Color(0xFF101829),
        borderRadius: BorderRadius.circular(19),
        border: Border.all(color: const Color(0xFF252D45)),
      ),
      child: Material(
        color: Colors.transparent,
        borderRadius: BorderRadius.circular(19),
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(19),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Container(
                  width: 46,
                  height: 46,
                  decoration: BoxDecoration(
                    color: const Color(0xFF242342),
                    borderRadius: BorderRadius.circular(14),
                  ),
                  child: Icon(
                    icon,
                    color: const Color(0xFFB5A7FF),
                    size: 23,
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        title,
                        style: const TextStyle(
                          fontSize: 14,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const SizedBox(height: 5),
                      Text(
                        subtitle,
                        style: const TextStyle(
                          color: Color(0xFF9AA7C2),
                          fontSize: 12,
                          height: 1.35,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(width: 8),
                const Icon(
                  Icons.arrow_forward_ios_rounded,
                  size: 14,
                  color: Color(0xFF8D91B5),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
  // HISTORY
  // ============================================================

  Widget _buildHistory() {
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 20, 20, 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildHeader(),

          const SizedBox(height: 30),

          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [
                  Color(0xFF192440),
                  Color(0xFF171A33),
                ],
              ),
              borderRadius: BorderRadius.circular(23),
              border: Border.all(color: const Color(0xFF303653)),
            ),
            child: Row(
              children: [
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    color: const Color(0xFF292647),
                    borderRadius: BorderRadius.circular(15),
                  ),
                  child: const Icon(
                    Icons.history_rounded,
                    color: Color(0xFFB5A7FF),
                    size: 25,
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Query history',
                        style: TextStyle(
                          fontSize: 23,
                          fontWeight: FontWeight.w800,
                          letterSpacing: -0.5,
                        ),
                      ),
                      const SizedBox(height: 5),
                      Text(
                        '${_history.length} saved ${_history.length == 1 ? 'query' : 'queries'}',
                        style: const TextStyle(
                          fontSize: 12,
                          color: Color(0xFF9AA7C2),
                        ),
                      ),
                    ],
                  ),
                ),
                if (_history.isNotEmpty)
                  IconButton(
                    tooltip: 'Clear history',
                    onPressed: _clearHistory,
                    style: IconButton.styleFrom(
                      backgroundColor: const Color(0xFF29223D),
                      foregroundColor: const Color(0xFFFFA6B8),
                    ),
                    icon: const Icon(Icons.delete_outline_rounded),
                  ),
              ],
            ),
          ),

          const SizedBox(height: 24),

          const Text(
            'RECENT QUERIES',
            style: TextStyle(
              fontSize: 10,
              letterSpacing: 1.4,
              fontWeight: FontWeight.w800,
              color: Color(0xFF9AA7C2),
            ),
          ),

          const SizedBox(height: 13),

          Expanded(
            child: _history.isEmpty
                ? Center(
                    child: Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(28),
                      decoration: BoxDecoration(
                        color: const Color(0xFF101829),
                        borderRadius: BorderRadius.circular(22),
                        border: Border.all(
                          color: const Color(0xFF252D45),
                        ),
                      ),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Container(
                            width: 62,
                            height: 62,
                            decoration: BoxDecoration(
                              color: const Color(0xFF242342),
                              borderRadius: BorderRadius.circular(20),
                            ),
                            child: const Icon(
                              Icons.manage_search_rounded,
                              size: 30,
                              color: Color(0xFFB5A7FF),
                            ),
                          ),
                          const SizedBox(height: 18),
                          const Text(
                            'Your next discovery starts here',
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                          const SizedBox(height: 8),
                          const Text(
                            'Ask MERIS a question and your recent queries will appear here.',
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              fontSize: 12,
                              height: 1.5,
                              color: Color(0xFF9AA7C2),
                            ),
                          ),
                        ],
                      ),
                    ),
                  )
                : ListView.builder(
                    itemCount: _history.length,
                    itemBuilder: (context, index) {
                      final query = _history[index];

                      return Container(
                        margin: const EdgeInsets.only(bottom: 10),
                        decoration: BoxDecoration(
                          color: const Color(0xFF101829),
                          borderRadius: BorderRadius.circular(18),
                          border: Border.all(
                            color: const Color(0xFF252D45),
                          ),
                        ),
                        child: Material(
                          color: Colors.transparent,
                          borderRadius: BorderRadius.circular(18),
                          child: InkWell(
                            borderRadius: BorderRadius.circular(18),
                            onTap: () => _selectExploreQuery(query),
                            child: Padding(
                              padding: const EdgeInsets.all(15),
                              child: Row(
                                children: [
                                  Container(
                                    width: 42,
                                    height: 42,
                                    decoration: BoxDecoration(
                                      color: const Color(0xFF242342),
                                      borderRadius: BorderRadius.circular(13),
                                    ),
                                    child: const Icon(
                                      Icons.chat_bubble_outline_rounded,
                                      color: Color(0xFFB5A7FF),
                                      size: 20,
                                    ),
                                  ),
                                  const SizedBox(width: 13),
                                  Expanded(
                                    child: Text(
                                      query,
                                      maxLines: 3,
                                      overflow: TextOverflow.ellipsis,
                                      style: const TextStyle(
                                        fontSize: 13,
                                        height: 1.4,
                                        fontWeight: FontWeight.w500,
                                      ),
                                    ),
                                  ),
                                  const SizedBox(width: 8),
                                  const Icon(
                                    Icons.arrow_forward_rounded,
                                    size: 18,
                                    color: Color(0xFF8D91B5),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ),
                      );
                    },
                  ),
          ),
        ],
      ),
    );
  }
  // NAVIGATION
  // ============================================================

  Widget _buildBottomNavigation() {
    return NavigationBar(
      height: 76,
      selectedIndex: _selectedIndex,
      onDestinationSelected: (index) {
        setState(() {
          _selectedIndex = index;
        });
      },
      backgroundColor: const Color(0xFF0B1120),
      indicatorColor: const Color(0xFF282547),
      labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
      destinations: const [
        NavigationDestination(
          icon: Icon(Icons.home_outlined),
          selectedIcon: Icon(Icons.home_rounded),
          label: 'Home',
        ),
        NavigationDestination(
          icon: Icon(Icons.explore_outlined),
          selectedIcon: Icon(Icons.explore_rounded),
          label: 'Explore',
        ),
        NavigationDestination(
          icon: Icon(Icons.history_outlined),
          selectedIcon: Icon(Icons.history_rounded),
          label: 'History',
        ),
      ],
    );
  }
}





