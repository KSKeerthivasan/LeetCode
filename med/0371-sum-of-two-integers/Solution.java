class Solution {
    public int getSum(int a, int b) {
        int partial_sum=a^b;
        int carry=a&b;
        int temp=0;
        while(carry!=0){
            carry=carry<<1;
            temp=partial_sum;
            partial_sum=temp^carry;
            carry=temp&carry;
        }
        return (partial_sum);
    }
}
