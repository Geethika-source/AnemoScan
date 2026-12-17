import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:8000';

export const options = {
    stages: [
        { duration: '10s', target: 2 },
        { duration: '10s', target: 5 },
        { duration: '20s', target: 5 },
        { duration: '10s', target: 0 },
    ],
    thresholds: {
        http_req_failed: ['rate<0.01'],
        http_req_duration: ['p(95)<2000'],
        checks: ['rate>0.99'],
    },
};

const payload = JSON.stringify({
    age_years: 25,
    sex: 'male',
    pregnancy: 'no',
    hemoglobin: 12.5,
    rbc_count: 4.5,
    mcv: 85,
    mch: 29,
    mchc: 33,
    rdw_cv: 13.5,
});

export default function () {
    const ready = http.get(`${BASE_URL}/ready`);

    check(ready, {
        'readiness status 200': (r) => r.status === 200,
    });

    const response = http.post(
        `${BASE_URL}/api/screen`,
        payload,
        {
            headers: {
                'Content-Type': 'application/json',
            },
        }
    );

    check(response, {
        'screening status 200': (r) => r.status === 200,
        'screening result present': (r) => {
            try {
                return r.json('severity') !== undefined;
            } catch (_) {
                return false;
            }
        },
    });

    sleep(1);
}

export function handleSummary(data) {
    return {
        'tests/reports/k6_summary.json':
            JSON.stringify(data, null, 2),
        stdout: JSON.stringify(data.metrics, null, 2),
    };
}