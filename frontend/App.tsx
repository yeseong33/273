import { StatusBar } from "expo-status-bar";
import { useEffect, useRef, useState } from "react";
import {
	ActivityIndicator,
	FlatList,
	KeyboardAvoidingView,
	Platform,
	Pressable,
	StyleSheet,
	Text,
	TextInput,
	View,
} from "react-native";

// 백엔드 주소. 웹은 localhost, 실기기 테스트 시 PC의 LAN IP로 바꿀 것.
const API_BASE = "http://localhost:8000/api/v1";

// 단톡방 시뮬레이션용 참석자. "나는 누구" 를 바꿔가며 여러 명을 흉내 낸다.
const PARTICIPANTS = ["지수", "민호", "서연"];
const AGENT_NAME = "에이전트";

type Message = { speaker: string; text: string };

export default function App() {
	const [roomId, setRoomId] = useState<string | null>(null);
	const [me, setMe] = useState<string>(PARTICIPANTS[0]);
	const [messages, setMessages] = useState<Message[]>([]);
	const [draft, setDraft] = useState("");
	const [sending, setSending] = useState(false);
	const [invoking, setInvoking] = useState(false);
	const [error, setError] = useState<string | null>(null);
	const listRef = useRef<FlatList<Message>>(null);

	useEffect(() => {
		fetch(`${API_BASE}/rooms`, { method: "POST" })
			.then((r) => r.json())
			.then((d) => setRoomId(d.room_id))
			.catch(() => setError("백엔드에 연결하지 못했어요. 서버가 켜져 있나요?"));
	}, []);

	async function send() {
		const text = draft.trim();
		if (!text || !roomId || sending) return;
		setSending(true);
		setError(null);
		setDraft("");
		// 낙관적 렌더링: 내 메시지를 먼저 보여준다.
		setMessages((prev) => [...prev, { speaker: me, text }]);
		try {
			const res = await fetch(`${API_BASE}/rooms/${roomId}/messages`, {
				method: "POST",
				headers: { "Content-Type": "application/json" },
				body: JSON.stringify({ speaker: me, text }),
			});
			if (!res.ok) throw new Error(String(res.status));
			const data = await res.json();
			setMessages(data.messages);
		} catch {
			setError("메시지 전송에 실패했어요.");
		} finally {
			setSending(false);
			requestAnimationFrame(() =>
				listRef.current?.scrollToEnd({ animated: true }),
			);
		}
	}

	// 명시 호출: 에이전트를 깨워 현재 대화를 판단하고 응답하게 한다.
	async function invokeAgent() {
		if (!roomId || invoking) return;
		setInvoking(true);
		setError(null);
		try {
			const res = await fetch(`${API_BASE}/rooms/${roomId}/agent`, {
				method: "POST",
			});
			if (!res.ok) throw new Error(String(res.status));
			const data = await res.json();
			setMessages(data.messages);
		} catch {
			setError("에이전트 응답에 실패했어요.");
		} finally {
			setInvoking(false);
			requestAnimationFrame(() =>
				listRef.current?.scrollToEnd({ animated: true }),
			);
		}
	}

	return (
		<KeyboardAvoidingView
			style={styles.container}
			behavior={Platform.OS === "ios" ? "padding" : undefined}
		>
			<View style={styles.header}>
				<Text style={styles.title}>일정 조율 단톡방</Text>
				<Text style={styles.room}>
					{roomId ? `room ${roomId}` : "연결 중…"}
				</Text>
			</View>

			<View style={styles.identityRow}>
				<Text style={styles.identityLabel}>나는:</Text>
				{PARTICIPANTS.map((p) => (
					<Pressable
						key={p}
						onPress={() => setMe(p)}
						style={[styles.chip, me === p && styles.chipActive]}
					>
						<Text style={[styles.chipText, me === p && styles.chipTextActive]}>
							{p}
						</Text>
					</Pressable>
				))}
			</View>

			<FlatList
				ref={listRef}
				style={styles.list}
				contentContainerStyle={styles.listContent}
				data={messages}
				keyExtractor={(_, i) => String(i)}
				renderItem={({ item }) => <Bubble message={item} me={me} />}
				onContentSizeChange={() =>
					listRef.current?.scrollToEnd({ animated: true })
				}
			/>

			{error && <Text style={styles.error}>{error}</Text>}

			<Pressable
				style={styles.agentBtn}
				onPress={invokeAgent}
				disabled={invoking || !roomId}
			>
				{invoking ? (
					<ActivityIndicator color="#92400e" />
				) : (
					<Text style={styles.agentBtnText}>에이전트 호출</Text>
				)}
			</Pressable>

			<View style={styles.inputRow}>
				<TextInput
					style={styles.input}
					value={draft}
					onChangeText={setDraft}
					placeholder={`${me}로 메시지 입력…`}
					onSubmitEditing={send}
					editable={!!roomId}
				/>
				<Pressable
					style={styles.sendBtn}
					onPress={send}
					disabled={sending || !roomId}
				>
					{sending ? (
						<ActivityIndicator color="#fff" />
					) : (
						<Text style={styles.sendText}>보내기</Text>
					)}
				</Pressable>
			</View>
			<StatusBar style="auto" />
		</KeyboardAvoidingView>
	);
}

function Bubble({ message, me }: { message: Message; me: string }) {
	const isAgent = message.speaker === AGENT_NAME;
	const isMine = message.speaker === me && !isAgent;
	return (
		<View
			style={[
				styles.bubbleWrap,
				isMine ? styles.bubbleRight : styles.bubbleLeft,
			]}
		>
			{!isMine && <Text style={styles.speaker}>{message.speaker}</Text>}
			<View
				style={[
					styles.bubble,
					isAgent
						? styles.bubbleAgent
						: isMine
							? styles.bubbleMine
							: styles.bubbleOther,
				]}
			>
				<Text style={[styles.bubbleText, isMine && styles.bubbleTextMine]}>
					{message.text}
				</Text>
			</View>
		</View>
	);
}

const styles = StyleSheet.create({
	container: { flex: 1, backgroundColor: "#f2f3f5" },
	header: {
		paddingTop: 56,
		paddingBottom: 12,
		paddingHorizontal: 16,
		backgroundColor: "#fff",
		borderBottomWidth: StyleSheet.hairlineWidth,
		borderColor: "#ddd",
		flexDirection: "row",
		alignItems: "baseline",
		justifyContent: "space-between",
	},
	title: { fontSize: 18, fontWeight: "700" },
	room: { fontSize: 12, color: "#999" },
	identityRow: {
		flexDirection: "row",
		alignItems: "center",
		gap: 8,
		paddingHorizontal: 16,
		paddingVertical: 10,
		backgroundColor: "#fff",
		borderBottomWidth: StyleSheet.hairlineWidth,
		borderColor: "#eee",
	},
	identityLabel: { fontSize: 13, color: "#666" },
	chip: {
		paddingHorizontal: 12,
		paddingVertical: 6,
		borderRadius: 16,
		backgroundColor: "#eceef1",
	},
	chipActive: { backgroundColor: "#3b82f6" },
	chipText: { fontSize: 13, color: "#444" },
	chipTextActive: { color: "#fff", fontWeight: "600" },
	list: { flex: 1 },
	listContent: { padding: 12, gap: 8 },
	bubbleWrap: { maxWidth: "80%" },
	bubbleLeft: { alignSelf: "flex-start" },
	bubbleRight: { alignSelf: "flex-end" },
	speaker: { fontSize: 11, color: "#888", marginBottom: 2, marginLeft: 4 },
	bubble: { paddingHorizontal: 12, paddingVertical: 8, borderRadius: 14 },
	bubbleMine: { backgroundColor: "#3b82f6" },
	bubbleOther: { backgroundColor: "#fff" },
	bubbleAgent: { backgroundColor: "#fef3c7" },
	bubbleText: { fontSize: 15, color: "#222" },
	bubbleTextMine: { color: "#fff" },
	error: {
		color: "#dc2626",
		textAlign: "center",
		paddingVertical: 6,
		fontSize: 13,
	},
	inputRow: {
		flexDirection: "row",
		gap: 8,
		padding: 10,
		backgroundColor: "#fff",
		borderTopWidth: StyleSheet.hairlineWidth,
		borderColor: "#ddd",
	},
	input: {
		flex: 1,
		backgroundColor: "#f2f3f5",
		borderRadius: 20,
		paddingHorizontal: 16,
		paddingVertical: 10,
		fontSize: 15,
	},
	sendBtn: {
		backgroundColor: "#3b82f6",
		borderRadius: 20,
		paddingHorizontal: 18,
		justifyContent: "center",
		alignItems: "center",
		minWidth: 68,
	},
	sendText: { color: "#fff", fontWeight: "600" },
	agentBtn: {
		marginHorizontal: 12,
		marginBottom: 4,
		paddingVertical: 10,
		borderRadius: 20,
		backgroundColor: "#fef3c7",
		alignItems: "center",
		justifyContent: "center",
	},
	agentBtnText: { color: "#92400e", fontWeight: "700", fontSize: 14 },
});
