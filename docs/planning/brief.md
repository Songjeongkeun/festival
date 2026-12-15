```json
{
  "overview": {
    "project_name": "사내 행사 참가 신청",
    "team_name": "오르빗팀",
    "team_members": [
      "김하나",
      "이두리"
    ],
    "written_on": "2026-12-15",
    "summary": "사내 동아리 행사에 정원을 정해 참가 신청을 받고, 자리가 차면 대기자로 받았다가 취소가 생기면 대기 순서대로 자동으로 참가 확정한다."
  },
  "user_problem": {
    "target_users": "사내 동아리 행사를 여는 운영진과 행사에 참가하려는 직원",
    "usage_context": "운영진이 볼링, 등산 같은 행사를 열고 참가자를 모을 때, 직원이 행사에 신청하거나 취소할 때",
    "current_method": "메신저 단체방에 행사 공지를 올리고 댓글로 신청을 받은 뒤, 운영진이 엑셀에 옮겨 적는다.",
    "pain_points": "정원을 넘겨 신청이 몰리면 누가 먼저 신청했는지 헷갈리고, 취소가 생겨도 다음 사람에게 연락이 늦어 빈자리로 행사를 치른다.",
    "evidence": [
      "지난 분기 행사 9회 가운데 6회가 신청 마감 뒤 취소로 빈자리가 생겼고, 빈자리는 평균 3자리였다."
    ]
  },
  "goals": {
    "expected_change": "직원이 웹에서 직접 신청하고 취소하며, 취소로 생긴 자리는 대기자가 바로 채운다.",
    "metrics": [
      {
        "name": "행사 당일 빈자리 수",
        "current_value": "행사당 평균 3자리",
        "target_value": "행사당 평균 0.5자리 이하",
        "measurement_method": "행사 당일 정원에서 참가 확정 인원을 뺀 값을 행사마다 평균 낸다.",
        "measurement_timing": "출시 3개월 뒤"
      }
    ]
  },
  "release_scope": {
    "features": [
      {
        "id": "FEAT-001",
        "name": "행사 등록",
        "behavior_and_value": "운영진이 행사 이름, 날짜, 장소, 정원, 설명을 입력하면 행사를 목록에 추가한다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "행사 이름, 날짜, 장소, 정원을 입력해 등록하면 행사 목록에 나타난다.",
          "정원이 1보다 작거나 100보다 크면 등록되지 않는다.",
          "오늘보다 이전 날짜로는 등록되지 않는다."
        ]
      },
      {
        "id": "FEAT-002",
        "name": "행사 목록과 참가 현황 보기",
        "behavior_and_value": "행사를 날짜가 가까운 순으로 보여 주고, 행사를 고르면 참가 확정자와 대기자 명단을 신청 순서대로 보여 준다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "행사 목록에 행사 이름, 날짜, 장소, 정원, 참가 확정 인원이 날짜가 가까운 행사부터 나타난다.",
          "지난 날짜의 행사는 목록에 나타나지 않는다.",
          "행사를 고르면 참가 확정자와 대기자가 따로 나뉘어 신청한 순서대로 나타난다.",
          "등록된 행사가 없으면 \"예정된 행사가 없습니다\"라고 나타난다."
        ]
      },
      {
        "id": "FEAT-003",
        "name": "참가 신청",
        "behavior_and_value": "이름과 취소 비밀번호를 입력해 신청하면, 자리가 남아 있으면 참가 확정, 자리가 없으면 대기자로 등록한다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "참가 확정 인원이 정원보다 적을 때 신청하면 '참가 확정'으로 등록된다.",
          "참가 확정 인원이 정원과 같을 때 신청하면 '대기'로 등록되고 대기 순번이 나타난다.",
          "같은 행사에 같은 이름으로 다시 신청하면 등록되지 않는다."
        ]
      },
      {
        "id": "FEAT-004",
        "name": "신청 취소와 대기자 자동 확정",
        "behavior_and_value": "신청할 때 정한 취소 비밀번호를 입력하면 신청을 취소하고, 참가 확정자가 취소하면 대기 1번을 참가 확정으로 바꾼다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "비밀번호가 맞으면 신청이 명단에서 사라진다.",
          "비밀번호가 틀리면 신청이 그대로 남는다.",
          "참가 확정자가 취소하면 대기 1번이 '참가 확정'으로 바뀌고, 남은 대기자의 순번이 하나씩 앞당겨진다.",
          "대기자가 취소하면 참가 확정 명단은 그대로이고, 뒤의 대기자 순번만 앞당겨진다."
        ]
      }
    ],
    "out_of_scope": [
      "로그인",
      "행사 수정과 삭제",
      "참가비 결제",
      "메신저나 메일 알림"
    ],
    "supported_platforms": [
      "PC 웹 브라우저"
    ],
    "project_type": "웹 서비스",
    "tech_stack": [
      {
        "area": "백엔드",
        "choice": "Python, FastAPI",
        "reason": "팀이 익숙하고 빠르게 만들 수 있다.",
        "origin": "explicit"
      },
      {
        "area": "화면",
        "choice": "React",
        "reason": "신청과 취소 결과를 새로고침 없이 명단에 바로 보여 줄 수 있다.",
        "origin": "explicit"
      },
      {
        "area": "데이터베이스",
        "choice": "SQLite",
        "reason": "별도 서버 없이 쓸 수 있다.",
        "origin": "explicit"
      }
    ],
    "service_components_and_integrations": "웹 화면, API 서버, 데이터베이스로 구성하고 외부 연동은 없다.",
    "access_install_and_run": "설치 없이 사내망에서 웹 주소로 접속한다."
  },
  "user_experience": {
    "flow": "운영진은 행사 등록에서 행사를 만든 뒤 행사 목록으로 돌아온다. 직원은 행사 목록에서 행사를 골라 참가 현황을 보고, 이름과 취소 비밀번호를 입력해 신청한다. 취소할 때는 참가 현황에서 자기 이름 옆의 취소 버튼을 누르고 비밀번호를 입력한다.",
    "screens": [
      {
        "id": null,
        "screen_or_step": "행사 목록",
        "displayed_information": "행사 이름, 날짜, 장소, 정원, 참가 확정 인원, 대기 인원",
        "input_fields": [],
        "user_action": "행사 고르기, 행사 등록 버튼 누르기",
        "next_screen": "참가 현황, 행사 등록",
        "related_features": [
          "FEAT-002"
        ]
      },
      {
        "id": null,
        "screen_or_step": "참가 현황",
        "displayed_information": "행사 정보, 남은 자리 수, 참가 확정자 명단, 대기자 명단과 대기 순번, 입력 오류 안내",
        "input_fields": [
          "이름",
          "취소 비밀번호"
        ],
        "user_action": "신청 버튼 누르기, 취소 버튼 누르고 비밀번호 입력하기, 목록으로 돌아가기",
        "next_screen": "행사 목록",
        "related_features": [
          "FEAT-002",
          "FEAT-003",
          "FEAT-004"
        ]
      },
      {
        "id": null,
        "screen_or_step": "행사 등록",
        "displayed_information": "입력 오류 안내",
        "input_fields": [
          "행사 이름",
          "날짜",
          "장소",
          "정원",
          "설명"
        ],
        "user_action": "내용을 입력하고 등록 버튼 누르기, 취소 버튼 누르기",
        "next_screen": "행사 목록",
        "related_features": [
          "FEAT-001"
        ]
      }
    ],
    "design_links": []
  },
  "policies": {
    "eligibility_and_permissions": "사내망에 접속한 직원은 누구나 행사를 등록하고 신청할 수 있고, 취소 비밀번호를 아는 사람만 그 신청을 취소할 수 있다.",
    "behavior_and_state_changes": "신청은 자리가 남아 있으면 '참가 확정', 없으면 '대기'로 시작한다. 참가 확정자가 취소하면 가장 먼저 신청한 대기자가 '참가 확정'이 된다. 취소한 신청은 명단에서 사라지고, 같은 이름으로 다시 신청할 수 있다.",
    "exceptions": [
      {
        "condition": "같은 행사에 같은 이름으로 다시 신청함",
        "system_response": "신청을 저장하지 않는다.",
        "user_guidance": "\"이미 신청한 이름입니다\"라고 보여 준다.",
        "recovery": "다른 이름을 입력하거나, 기존 신청을 취소한 뒤 다시 신청하게 한다.",
        "related_features": [
          "FEAT-003"
        ]
      },
      {
        "condition": "취소 비밀번호가 틀림",
        "system_response": "신청을 취소하지 않는다.",
        "user_guidance": "\"비밀번호가 맞지 않습니다\"라고 보여 준다.",
        "recovery": "비밀번호를 다시 입력하게 한다.",
        "related_features": [
          "FEAT-004"
        ]
      },
      {
        "condition": "두 사람이 마지막 한 자리에 동시에 신청함",
        "system_response": "먼저 저장된 신청만 '참가 확정'으로 하고, 나중 신청은 '대기'로 저장한다.",
        "user_guidance": "대기로 저장된 사람에게 \"자리가 다 차서 대기 1번으로 신청되었습니다\"처럼 순번과 함께 보여 준다.",
        "recovery": "원하지 않으면 바로 취소할 수 있게 한다.",
        "related_features": [
          "FEAT-003"
        ]
      },
      {
        "condition": "정원이나 날짜가 규칙에 맞지 않는 행사를 등록하려고 함",
        "system_response": "행사를 등록하지 않는다.",
        "user_guidance": "해당 칸 아래에 \"정원은 1명부터 100명까지 입력해 주세요\" 또는 \"오늘 이후 날짜를 골라 주세요\"라고 보여 준다.",
        "recovery": "이미 입력한 내용을 유지하고 잘못된 칸만 고치게 한다.",
        "related_features": [
          "FEAT-001"
        ]
      }
    ],
    "open_considerations": [
      "대기자가 참가 확정되었을 때 메신저로 알리는 기능은 출시 후 검토한다."
    ]
  },
  "data_rules": {
    "fields": [
      {
        "name": "행사",
        "purpose": "신청을 받을 행사 구분과 목록 표시",
        "source": "운영진 입력",
        "format_and_structure": "행사 이름(30자 이하), 날짜, 장소(30자 이하), 정원(1~100 정수), 설명(200자 이하, 선택)",
        "required": null,
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "name": "신청자 이름",
        "purpose": "명단 표시와 중복 신청 확인",
        "source": "사용자 입력",
        "format_and_structure": "20자 이하 글자",
        "required": true,
        "related_features": [
          "FEAT-003",
          "FEAT-002"
        ]
      },
      {
        "name": "취소 비밀번호",
        "purpose": "신청을 취소할 수 있는 사람 확인",
        "source": "사용자 입력",
        "format_and_structure": "숫자 4자리",
        "required": true,
        "related_features": [
          "FEAT-003",
          "FEAT-004"
        ]
      },
      {
        "name": "신청 상태와 신청 시각",
        "purpose": "참가 확정과 대기 구분, 대기 순번 계산",
        "source": "시스템이 신청과 취소에 따라 기록",
        "format_and_structure": "참가 확정, 대기 가운데 하나와 신청한 날짜·시각",
        "required": true,
        "related_features": [
          "FEAT-003",
          "FEAT-004"
        ]
      }
    ],
    "storage_and_management": "행사와 신청은 데이터베이스에 저장한다. 대기 순번은 저장하지 않고 대기자의 신청 시각 순서로 계산한다. 취소 비밀번호는 원래 값을 알 수 없게 해시로 저장한다.",
    "input_validation": "이름과 장소는 앞뒤 공백을 뺀 뒤 한 글자 이상이어야 한다. 같은 행사 안에서 이름은 앞뒤 공백을 뺀 값으로 중복을 확인한다.\n행사 이름·날짜·장소·정원은 필수이고 설명은 선택이다.",
    "error_and_integrity_handling": "신청, 취소, 대기자 확정은 한 번에 처리해서 중간에 실패하면 아무것도 바뀌지 않게 한다. 참가 확정 인원은 어떤 경우에도 정원을 넘지 않는다."
  },
  "release_plan": {
    "milestones": [
      {
        "stage": "개발",
        "schedule": "2026-12-16 ~ 2026-12-18",
        "owner": "김하나",
        "deliverable": "사내 행사 참가 신청 웹 서비스",
        "completion_criteria": "네 기능의 완료 기준을 모두 통과한다."
      },
      {
        "stage": "출시",
        "schedule": "2026-12-21",
        "owner": "이두리",
        "deliverable": "사내 접속 주소",
        "completion_criteria": "직원이 주소로 접속해 행사에 신청하고 취소할 수 있다."
      }
    ],
    "pre_launch_checks": [
      "정원이 찬 행사에 신청하면 대기로 들어가는지, 참가 확정자가 취소하면 대기 1번이 확정되는지, 틀린 비밀번호로 취소되지 않는지 확인한다."
    ],
    "post_launch_checks": [
      "3개월 뒤 행사당 평균 빈자리 수가 0.5자리 이하인지 확인한다."
    ],
    "glossary_and_references": [
      {
        "name": "참가 확정",
        "definition": "정원 안에 들어 행사에 참가하기로 정해진 신청",
        "url": null
      },
      {
        "name": "대기",
        "definition": "정원이 차서 자리가 나기를 기다리는 신청. 먼저 신청한 사람부터 순번을 받는다.",
        "url": null
      }
    ]
  }
}
```